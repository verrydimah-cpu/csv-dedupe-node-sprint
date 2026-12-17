"""Fastest CSV Dedupe Sprint in Node — entry generator.

Writes entry.txt holding a complete Node program (main.mjs) that reads
/input/<id>.in and writes the deduplicated CSV to /output/<id>.out.

Design of the emitted program (one pass, O(n) time, O(unique rows) memory):
  * the whole input is read once and split into lines (CRLF tolerated);
  * the final newline and a single trailing empty line are dropped;
  * the header is emitted once, unchanged, and never enters the dedupe set,
    so a data row equal to the header is still kept on first sight;
  * data rows are compared as whole lines against a Set — first occurrence
    wins, original order is preserved, later exact duplicates are dropped.
    Each row costs a single Set lookup: the set's size grows only when a row
    is new, which is exactly the keep/drop signal, and the loop walks the
    split lines by index so no second copy of the rows is ever made;
  * output is built in an array and written in a single write, every line
    terminated by a newline. Empty input produces an empty output file.
  * <id> comes from argv[2] when given, else from the .in file in /input.
"""

import os

PROGRAM = """\
import {readFileSync, writeFileSync, readdirSync, mkdirSync} from 'node:fs';

// id from argv, else the .in file in /input
const id=process.argv[2]??readdirSync('/input').find(f=>f.endsWith('.in')).slice(0,-3);
const text=readFileSync(`/input/${id}.in`,'utf8');
mkdirSync('/output',{recursive:true});
if(!text){writeFileSync(`/output/${id}.out`,'');process.exit(0);}
const lines=text.split(/\\r?\\n/);
if(lines.at(-1)==='')lines.pop(); // final newline
if(lines.length>1&&lines.at(-1)==='')lines.pop(); // trailing empty line
const seen=new Set(),out=[lines[0]]; // header once, unchanged, never deduped
for(let i=1;i<lines.length;i++){
  const n=seen.size;
  seen.add(lines[i]); // one lookup: size grows only on first sight
  if(seen.size>n)out.push(lines[i]);
}
writeFileSync(`/output/${id}.out`,out.join('\\n')+'\\n');
"""


def main() -> None:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as fh:
        fh.write(PROGRAM)


if __name__ == "__main__":
    main()
