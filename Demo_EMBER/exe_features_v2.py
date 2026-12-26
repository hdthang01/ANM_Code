import importlib.util, json, re, sys, struct, subprocess, time, os
import numpy as np
from sklearn.feature_extraction import FeatureHasher

PE_READER = '\n# Đọc định dạng PE trong một tiến trình riêng. Chỉ nhận dữ liệu qua stdin.\nimport sys, json\nif sys.platform.startswith("linux"):\n    import resource\n    resource.setrlimit(resource.RLIMIT_CPU, (20, 20))\n    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))\n    resource.setrlimit(resource.RLIMIT_AS, (1536*1024**2, 1536*1024**2))\nsys.path.insert(0,sys.argv[1])\nimport lief\nlief.logging.disable()\ndata = sys.stdin.buffer.read()\npe = lief.PE.parse(data)\nif pe is None or len(pe.sections) == 0 or len(pe.sections) != pe.header.numberof_sections:\n    raise ValueError("Invalid PE")\ndef name(x):\n    return x.decode("utf-8", "replace") if isinstance(x, bytes) else str(x)\nh, o = pe.header, pe.optional_header\nflags = {"NEED_32BIT_MACHINE": "CHARA_32BIT_MACHINE"}\ncoff = dict(timestamp=h.time_date_stamps, machine=h.machine.name,\n            characteristics=[flags.get(c.name,c.name) for c in h.characteristics_list])\nopt = {k:getattr(o,k) for k in (\n    "major_image_version","minor_image_version","major_linker_version","minor_linker_version",\n    "major_operating_system_version","minor_operating_system_version","major_subsystem_version",\n    "minor_subsystem_version","sizeof_code","sizeof_headers","sizeof_heap_commit")}\nopt.update(subsystem=o.subsystem.name, magic=o.magic.name, dll_characteristics=[\n    f.name for f in lief.PE.OptionalHeader.DLL_CHARACTERISTICS if o.dll_characteristics & f.value])\nsections = [dict(name=name(s.name), size=s.size, entropy=s.entropy, vsize=s.virtual_size,\n                 props=[c.name for c in s.characteristics_lists]) for s in pe.sections]\nentry = pe.section_from_rva(o.addressof_entrypoint)\nentry_name = (name(entry.name) if entry is not None else\n              next((s[\'name\'] for s in sections if \'MEM_EXECUTE\' in s[\'props\']),""))\nimports = {}\nfor dll in pe.imports:\n    bucket = imports.setdefault(name(dll.name),[])\n    for item in dll.entries:\n        bucket.append("ordinal"+str(item.ordinal) if item.is_ordinal else name(item.name)[:10000])\nexports = [name(f.name)[:10000] for f in pe.exported_functions]\ngeneral = dict(size=len(data),vsize=pe.virtual_size, has_debug=int(pe.has_debug),\n               exports=len(exports),imports=len(pe.imported_functions),\n               has_relocations=int(pe.has_relocations),has_resources=int(pe.has_resources),\n               has_signature=int(pe.has_signatures),has_tls=int(pe.has_tls),symbols=len(pe.symbols))\nprint(json.dumps(dict(header=dict(coff=coff, optional=opt), general=general,\n                      section=dict(entry=entry_name, sections=sections), imports=imports,\n                      exports=exports, datadirectories=[dict(name=d.type.name,size=d.size,virtual_address=d.rva) for d in pe.data_directories]), allow_nan=False))\n'

def vector_v2(record):
    def hashed(seq, width, kind="string"):
        return FeatureHasher(n_features=width,input_type=kind).transform([seq]).toarray()[0]
    def norm(a):
        a = np.asarray(a, dtype=np.float32)
        return a / max(a.sum(), 1)
    text = record["strings"]
    string_stats = [text["numstrings"],text["avlength"],text["printables"],
                    *(np.asarray(text["printabledist"])/max(1,text["printables"])),
                    *(text[k] for k in ("entropy","paths","urls","registry","MZ"))]
    general = [record["general"][k] for k in ("size","vsize","has_debug","exports","imports",
               "has_relocations","has_resources","has_signature","has_tls","symbols")]
    h = record["header"]["coff"]
    o = record["header"]["optional"]
    header = [h["timestamp"]]
    for names in ([h["machine"]], h["characteristics"], [o["subsystem"]], o["dll_characteristics"], [o["magic"]]):
        header.extend(hashed(names,10))
    header.extend(o[k] for k in ("major_image_version","minor_image_version","major_linker_version",
        "minor_linker_version","major_operating_system_version","minor_operating_system_version",
        "major_subsystem_version","minor_subsystem_version","sizeof_code","sizeof_headers","sizeof_heap_commit"))
    parts = record["section"]["sections"]
    start = record["section"]["entry"]
    sec = [len(parts),sum(s["size"]==0 for s in parts),sum(not s["name"] for s in parts),
           sum({"MEM_READ","MEM_EXECUTE"}.issubset(s["props"]) for s in parts),
           sum("MEM_WRITE" in s["props"] for s in parts)]
    for key in ("size","entropy","vsize"):
        sec.extend(hashed([(s["name"],s[key]) for s in parts],50,"pair"))
    sec.extend(hashed(list(start),50))
    sec.extend(hashed([k for s in parts if s["name"]==start for k in s["props"]],50))
    deps = record["imports"]
    modules = sorted({s.lower() for s in deps})
    symbols = [s.lower()+":"+f for s in deps for f in deps[s]]
    x = np.concatenate([norm(record["histogram"]),norm(record["byteentropy"]),string_stats,general,
                        header,sec,hashed(modules,256),hashed(symbols,1024),hashed(record["exports"],128)])
    directories = np.zeros(30, dtype=np.float32)
    for i, entry in enumerate(record['datadirectories'][:15]):
        directories[2*i] = entry['size']
        directories[2*i+1] = entry['virtual_address']
    x = np.concatenate([x, directories]).astype(np.float32)
    if x.shape!=(2381,) or not np.isfinite(x).all():
        raise ValueError("Vector đặc trưng không hợp lệ. Không chấm điểm.")
    return x

def byte_features(data):
    a = np.frombuffer(data,dtype=np.uint8)
    hist = np.bincount(a, minlength=256)
    bins = np.zeros((16,16),dtype=np.int64)
    for start in range(0,max(1,a.size-2047),1024):
        counts = np.bincount(a[start:start+2048] >> 4,minlength=16)
        q = counts[counts>0].astype(np.float32)/2048
        row = min(15,int(-4*np.sum(q*np.log2(q))))
        bins[row] += counts
    printable = np.zeros(96,dtype=np.int64)
    count = 0
    for match in re.finditer(rb"[\x20-\x7f]{5,}",data):
        count += 1
        printable += np.bincount(a[match.start():match.end()]-32,minlength=96)
    n = int(printable.sum())
    q = printable[printable>0].astype(np.float32)/max(n,1)
    stats = dict(numstrings=count,avlength=n/max(1,count),printables=n,printabledist=printable,
                 entropy=float(-np.sum(q*np.log2(q))),paths=len(re.findall(rb"c:\\",data,re.I)),
                 urls=len(re.findall(rb"https?://",data,re.I)),registry=data.count(b"HKEY_"),MZ=data.count(b"MZ"))
    return dict(histogram=hist,byteentropy=bins.ravel(),strings=stats)

def validate_exe(filename, data):
    if not filename.lower().endswith(".exe"):
        raise ValueError("Hãy chọn một tệp có đuôi .exe.")
    if len(data)>MAX_BYTES:
        raise ValueError("Demo nhận tối đa 32 MiB mỗi tệp.")
    if len(data)<64 or data[:2]!=b"MZ":
        raise ValueError("Thiếu tiêu đề MZ của tệp Windows.")
    offset = struct.unpack_from("<I",data,60)[0]
    if offset<64 or offset+26>len(data) or data[offset:offset+4]!=b"PE\0\0":
        raise ValueError("Không tìm thấy tiêu đề PE hợp lệ.")
    machine,nsec,_,_,_,optlen,flags = struct.unpack_from("<HHIIIHH",data,offset+4)
    magic = struct.unpack_from("<H",data,offset+24)[0]
    if flags & 0x2000 or not (flags & 2) or not machine:
        raise ValueError("Demo chỉ nhận chương trình EXE, không nhận thư viện DLL.")
    table = offset+24+optlen
    if magic not in (0x10b,0x20b) or optlen < (96 if magic==0x10b else 112) or not 1<=nsec<=96 or table+40*nsec>len(data):
        raise ValueError("Tiêu đề hoặc bảng phân đoạn PE không hợp lệ.")
    for k in range(nsec):
        size, ptr = struct.unpack_from("<II",data,table+k*40+16)
        if size and (ptr<table+40*nsec or ptr+size>len(data)):
            raise ValueError("Tệp thiếu dữ liệu của phân đoạn PE.")

def read_exe(filename, data):
    validate_exe(filename,data)
    try:
        lib_dir = os.path.dirname(os.path.dirname(importlib.util.find_spec("lief").origin))
        run = subprocess.run([sys.executable,"-I","-c",PE_READER,lib_dir],input=data,
                             stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
                             check=True,timeout=25,env={**os.environ,"OPENBLAS_NUM_THREADS":"1"})
        record = json.loads(run.stdout)
    except subprocess.TimeoutExpired as exc:
        raise ValueError("Đọc PE quá 25 giây, đã dừng và không chấm điểm.") from exc
    except (subprocess.CalledProcessError,ValueError) as exc:
        raise ValueError("LIEF không đọc được tệp này. Kiểm tra tệp và chạy lại ô 2.") from exc
    record.update(byte_features(data))
    return record

MAX_BYTES = 32*1024**2
