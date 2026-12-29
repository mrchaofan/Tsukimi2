"""Embed a binary glTF and a bundled Three.js viewer into a self-contained HTML file."""
from pathlib import Path
import argparse, base64, os, struct, tempfile
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('model',type=Path,nargs='?',default=ROOT/'Tsukimi.glb')
parser.add_argument('-o','--output',type=Path,default=ROOT/'index.html')
args=parser.parse_args()
if args.output.suffix.lower()!='.html' or args.output.resolve()==args.model.resolve():
    parser.error('The output file needs an .html extension and must be separate from the GLB.')
with args.model.open('rb') as src:
    magic,version,size=struct.unpack('<4sII',src.read(12))
    if magic!=b'glTF' or version!=2 or size!=args.model.stat().st_size:
        parser.error('Expected a valid glTF 2.0 binary model.')
    src.seek(0)
    template=(HERE/'template.html').read_text(encoding='utf8')
    template=template.replace('%%LICENSE%%',(HERE/'three.LICENSE.txt').read_text(encoding='utf8'))
    template=template.replace('%%JS%%',(HERE/'stage.bundle.js').read_text(encoding='utf8').replace('</script',r'<\/script'))
    template=template.replace('%%ORIGINAL%%',base64.b64encode((ROOT/'参考图.png').read_bytes()).decode('ascii'))
    before,after=template.split('%%GLB%%')
    with tempfile.NamedTemporaryFile(dir=args.output.parent,suffix='.html',delete=False) as dst:
        dst.write(before.encode('utf8'))
        for chunk in iter(lambda:src.read(3*1024*1024),b''):
            dst.write(base64.b64encode(chunk))
        dst.write(after.encode('utf8'))
    os.replace(dst.name,args.output)
print(f'{args.output}   {args.output.stat().st_size:,} bytes')
