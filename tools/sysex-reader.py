# note: i haven't tested this very thoroughly so apologies if some things are broken
# -stin

import os
from argparse import ArgumentParser

def readSysEx(inputFile, nameLength, dataSize, startOffset, endOffset, numbersEnabled, leadingZeroes, numStartIndex, outputFile):
    # clear output file's contents
    f = open(outputFile, mode="w")
    f.write("")

    with open(outputFile, mode="a", encoding="utf-8") as out:
        with open(inputFile, mode="rb") as f:
            # set end offset to the input file's total size if none specified
            if endOffset == None: endOffset = os.path.getsize(inputFile)

            curOffset = startOffset
            patchIndex = 0

            # main loop
            while curOffset < endOffset:
                f.seek(curOffset)
                curPatchName = f.read(nameLength).decode("utf-8")

                # add patch numbers and leading zeroes if specified
                if numbersEnabled:
                    if leadingZeroes > 1:
                        curPatchNum = format(patchIndex+numStartIndex, f"0{str(leadingZeroes)}")
                    else: curPatchNum = patchIndex+numStartIndex
                    space = " "
                    numPrint = f"num: {curPatchNum}, "
                else:
                    curPatchNum = ""
                    space = ""
                    numPrint = ""

                out.write(f"{curPatchNum}{space}{curPatchName.strip()}\n")
                print(f"offset: {hex(curOffset)} ({curOffset}), {numPrint}name: {curPatchName}")

                curOffset += dataSize
                patchIndex += 1

defOutput = "syx-output.txt"

parser = ArgumentParser(description="reads System Exclusive patch data (or any binary file) for the \"every path ever\" sheet")
parser.add_argument("input", 
                    help="input .syx or other file")
parser.add_argument("name_length", 
                    help="max character length of the patch name (accepts decimal or hex prefixed with \"0x\")")
parser.add_argument("data_size", 
                    help="how many bytes of data between patches, including the patch names (accepts decimal or hex prefixed with \"0x\")")
parser.add_argument("-s", "--startoffset", default=0x0,
                    help="what offset to start reading patch names from (default: start of file, accepts decimal or hex prefixed with \"0x\")")
parser.add_argument("-e", "--endoffset", 
                    help="what offset to stop reading patches at (default: end of file, accepts decimal or hex prefixed with \"0x\")")
parser.add_argument("-n", "--numbers", action="store_true", 
                    help="(optional) include patch numbers in the output")
parser.add_argument("-z", "--zeroes", type=int, choices=[2, 3, 4, 5], default=1, 
                    help="(optional) how many leading zeroes in the patch number (default: 1)")
parser.add_argument("-si", "--startindex", type=int, choices=[0, 1], default=1,
                    help="(optional) whether patch numbers should start at 0 or 1 (default: 1)")
parser.add_argument("-o", "--output", default=defOutput,
                    help=f"output file (default: {defOutput})")
args = parser.parse_args()

# convert hex offsets to int
nameLengthConv = int(args.name_length, 16) if args.name_length.startswith("0x") else args.name_length
dataSizeConv = int(args.data_size, 16) if args.data_size.startswith("0x") else args.data_size
if args.startoffset is not None and args.startoffset.startswith("0x"):
    startOffsetConv = int(args.startoffset, 16)
else: startOffsetConv = args.startoffset
if args.endoffset is not None and args.endoffset.startswith("0x"):
    endOffsetConv = int(args.endoffset, 16)
else: endOffsetConv = args.endoffset

# example: for DX7 sysex, start offset: 0x7C (124), name length: 0xA (10), data size: 0x80 (128)
# sysex-reader.py rom1a.syx -s 0x7C 0xA 0x80 -n -z 2
readSysEx(args.input, nameLengthConv, dataSizeConv, startOffsetConv, endOffsetConv, args.numbers, args.zeroes, args.startindex, args.output)

print(f"successfully exported patch names to: {args.output}")