using System;
using System.IO;
using LibHac;
using LibHac.Common;
using LibHac.Common.Keys;
using LibHac.Fs;
using LibHac.Fs.Fsa;
using LibHac.FsSystem;
using LibHac.Spl;
using LibHac.Tools.Es;
using LibHac.Tools.Fs;
using LibHac.Tools.FsSystem;
using LibHac.Tools.FsSystem.NcaUtils;
using Path = System.IO.Path;

// Switch dump -> ExeFS + RomFS plain-file extractor for the native recomps in
// this repo (UltraTears/TOTK, Country-Box/DKC, …). Those ports refuse encrypted
// packages (.xci/.nsp/.nca) and read no keys, so they need the ExeFS + RomFS as
// plain files, with any update already merged in.
//
//   dotnet run -c Release -- <base.xci|base.nsp> <update.nsp|none> <prod.keys> <title.keys> <outDir>
//
// - base may be an .xci (reads the Secure partition) or an .nsp (a PFS of NCAs).
// - update is optional: pass "none" or "-" (or a path that does not exist) to
//   extract the base alone. With an update, the RomFS is the base Data section
//   patched by the update's BKTR (indirect / AES-CTR-EX) layer — something only
//   the full .NET LibHac does (hactool reports "Invalid BKTR layout", and the
//   Rust ports do not implement BKTR). LibHac 0.19.0 comes from NuGet
//   (nuget.org/packages/LibHac), independent of the DMCA'd GitHub mirrors.
//
// title.keys holds the ENCRYPTED titlekey (rights_id = enc_titlekey); LibHac
// decrypts it with the titlekek internally.

class Program
{
    static int Main(string[] args)
    {
        if (args.Length < 5)
        {
            Console.Error.WriteLine("usage: UtExtract <base.xci|base.nsp> <update.nsp|none> <prod.keys> <title.keys> <outDir>");
            return 2;
        }
        string basePkg = args[0], updPkg = args[1], prodKeys = args[2], titleKeys = args[3], outDir = args[4];

        KeySet keySet = KeySet.CreateDefaultKeySet();
        ExternalKeyReader.ReadKeyFile(keySet, prodKeys, titleKeys, (string)null, (IProgressReport)null);

        // --- base program NCA (from an XCI secure partition or an NSP PFS) ---
        var baseStorage = new LocalStorage(basePkg, FileAccess.Read);
        IFileSystem baseFs;
        if (basePkg.EndsWith(".xci", StringComparison.OrdinalIgnoreCase))
        {
            var xci = new Xci(keySet, baseStorage);
            baseFs = xci.OpenPartition(XciPartitionType.Secure);
        }
        else
        {
            var basePfs = new PartitionFileSystem();
            basePfs.Initialize(baseStorage).ThrowIfFailure();
            // A store-bought NSP carries its own ticket(s); import the encrypted
            // titlekey so the program NCA can be decrypted without title.keys.
            ImportTickets(keySet, basePfs);
            baseFs = basePfs;
        }
        Nca baseProg = FindProgramNca(keySet, baseFs);
        Console.WriteLine($"base program NCA: TitleId={baseProg.Header.TitleId:x16}");

        bool haveUpdate = updPkg != "none" && updPkg != "-" && File.Exists(updPkg);

        IFileSystem romfs, exefs;
        if (haveUpdate)
        {
            var nspStorage = new LocalStorage(updPkg, FileAccess.Read);
            var pfs = new PartitionFileSystem();
            pfs.Initialize(nspStorage).ThrowIfFailure();
            ImportTickets(keySet, pfs);
            Nca patchProg = FindProgramNca(keySet, pfs);
            Console.WriteLine($"patch program NCA: TitleId={patchProg.Header.TitleId:x16}");

            // romfs = base Data section patched by the update (BKTR)
            romfs = baseProg.OpenFileSystemWithPatch(patchProg, NcaSectionType.Data, IntegrityCheckLevel.ErrorOnInvalid);
            // exefs = patch code section (full, not BKTR); fall back to base
            try { exefs = patchProg.OpenFileSystem(NcaSectionType.Code, IntegrityCheckLevel.ErrorOnInvalid); }
            catch { exefs = baseProg.OpenFileSystem(NcaSectionType.Code, IntegrityCheckLevel.ErrorOnInvalid); }
        }
        else
        {
            Console.WriteLine("no update: extracting the base package alone");
            romfs = baseProg.OpenFileSystem(NcaSectionType.Data, IntegrityCheckLevel.ErrorOnInvalid);
            exefs = baseProg.OpenFileSystem(NcaSectionType.Code, IntegrityCheckLevel.ErrorOnInvalid);
        }

        Extract(exefs, Path.Combine(outDir, "exefs"));
        Extract(romfs, Path.Combine(outDir, "romfs"));
        Console.WriteLine("DONE");
        return 0;
    }

    static void ImportTickets(KeySet keySet, IFileSystem fs)
    {
        foreach (DirectoryEntryEx entry in fs.EnumerateEntries("/", "*.tik"))
        {
            using var file = new UniqueRef<IFile>();
            fs.OpenFile(ref file.Ref, entry.FullPath.ToU8Span(), OpenMode.Read).ThrowIfFailure();
            var ticket = new Ticket(file.Release().AsStorage().AsStream());
            var rightsId = new RightsId(ticket.RightsId);
            var accessKey = new AccessKey(ticket.GetTitleKey(keySet));
            keySet.ExternalKeySet.Add(rightsId, accessKey).ThrowIfFailure();
            Console.WriteLine($"imported ticket: {entry.Name}");
        }
    }

    static Nca FindProgramNca(KeySet keySet, IFileSystem fs)
    {
        foreach (DirectoryEntryEx entry in fs.EnumerateEntries("/", "*.nca"))
        {
            using var file = new UniqueRef<IFile>();
            fs.OpenFile(ref file.Ref, entry.FullPath.ToU8Span(), OpenMode.Read).ThrowIfFailure();
            var nca = new Nca(keySet, file.Release().AsStorage());
            if (nca.Header.ContentType == NcaContentType.Program)
                return nca;
        }
        throw new InvalidDataException("no Program NCA found");
    }

    static void Extract(IFileSystem fs, string outDir)
    {
        Directory.CreateDirectory(outDir);
        int n = 0;
        foreach (DirectoryEntryEx entry in fs.EnumerateEntries("/", "*", SearchOptions.RecurseSubdirectories))
        {
            if (entry.Type != DirectoryEntryType.File) continue;
            string rel = entry.FullPath.TrimStart('/').Replace('/', Path.DirectorySeparatorChar);
            string dest = Path.Combine(outDir, rel);
            Directory.CreateDirectory(Path.GetDirectoryName(dest)!);

            using var file = new UniqueRef<IFile>();
            fs.OpenFile(ref file.Ref, entry.FullPath.ToU8Span(), OpenMode.Read).ThrowIfFailure();
            file.Get.GetSize(out long size).ThrowIfFailure();

            using var dst = File.Create(dest);
            byte[] buf = new byte[1 << 20];
            long off = 0;
            while (off < size)
            {
                int toRead = (int)Math.Min(buf.Length, size - off);
                file.Get.Read(out long br, off, buf.AsSpan(0, toRead), ReadOption.None).ThrowIfFailure();
                if (br <= 0) break;
                dst.Write(buf, 0, (int)br);
                off += br;
            }
            n++;
        }
        Console.WriteLine($"extracted {n} files -> {outDir}");
    }
}
