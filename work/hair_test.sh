/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -t 6 --python-exit-code 1 -P work/hair_test.py > work/hair_render.log 2>&1 || { tail -30 work/hair_render.log;exit 1; }
python3 - <<'PY'
from PIL import Image
import os
n=int(os.environ.get("VIEWS","4"))
d=Image.new('RGB',(1100,550*((n+1)//2)))
for i in range(n):
    d.paste(Image.open(f"work/hair_view{i}.png"),((i%2)*550,(i//2)*550))
d.save("work/hair_print.png")
PY
