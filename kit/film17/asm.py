import re
src=open('/home/claude/film6/asm_src.py').read()
exec(src[src.index("f=open('/home/claude/film6/film.mjs')"):])
import re
q='/home/claude/film6/long.mjs';t=open(q).read().replace("'mr otis'","'mister otis'");open(q,'w').write(t)
