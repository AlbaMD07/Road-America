import sys, json
from pathlib import Path
sys.path.insert(0, "/home/user/Road-America/vendor/kuwait-f1-mod/tools/render")
argv = sys.argv[sys.argv.index("--") + 1:]
from kmtrender import blend
scene, views, out = argv[0], argv[1], argv[2]
paths = blend.render(Path(scene), json.load(open(views)), Path(out), samples=int(argv[3]), size=(960, 540))
print("RENDERED", len(paths))
