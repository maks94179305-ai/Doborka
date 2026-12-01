#!/usr/bin/env python3
from pathlib import Path
p = Path("src/components/archive-view.tsx")
s = p.read_text()
if "pushBackHandler" in s:
    print("already"); raise SystemExit(0)
s = s.replace(
    'import { unpublishHistory } from "@/lib/team-sync";',
    'import { pushBackHandler } from "@/lib/back-gesture";\nimport { unpublishHistory } from "@/lib/team-sync";',
    1,
)
marker = '  const [openSub, setOpenSub] = useState<null | "cutting" | "scheme">(null);'
effects = """
  useEffect(() => {
    if (!openSub) return;
    return pushBackHandler(() => {
      setOpenSub(null);
      return true;
    });
  }, [openSub]);
  useEffect(() => {
    if (!openFolder) return;
    return pushBackHandler(() => {
      if (openSub) {
        setOpenSub(null);
        return true;
      }
      setOpenFolder(null);
      setPicked([]);
      return true;
    });
  }, [openFolder, openSub]);
"""
if marker not in s:
    raise SystemExit("marker missing")
s = s.replace(marker, marker + effects, 1)
idx = s.find("function SchemeZoom")
ret = s.find("return (", idx)
if idx > 0 and ret > idx and "onClose(); return true" not in s[idx:ret]:
    s = s[:ret] + "  useEffect(() => pushBackHandler(() => { onClose(); return true; }), [onClose]);\n  " + s[ret:]
p.write_text(s)
print("archive swipe ok")
