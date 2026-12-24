# note: i haven't tested this very thoroughly so apologies if some things are broken
# -stin

import os
from argparse import ArgumentParser

def readSysEx(inputFile, bankName, nameLength, dataSize, startOffset, endOffset, numbersEnabled, resetNum, leadingZeroes, numStartIndex, outputFile):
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
                    patchNumTemp = (patchIndex%resetNum)+numStartIndex if resetNum is not None else patchIndex+numStartIndex
                    if leadingZeroes > 1:
                        curPatchNum = format(patchNumTemp, f"0{str(leadingZeroes)}")
                    else: curPatchNum = patchNumTemp
                    space = " "
                    numPrint = f"num: {curPatchNum}, "
                else:
                    curPatchNum = ""
                    space = ""
                    numPrint = ""

                # add filename+tab if directory specified
                bankNameTab = bankName+"\t" if bankName is not None else ""

                out.write(f"{bankNameTab}{curPatchNum}{space}{curPatchName.rstrip()}\n")
                print(f"offset: {hex(curOffset)} ({curOffset}), {numPrint}name: {curPatchName}")

                curOffset += dataSize
                patchIndex += 1

defOutput = "syx-output.txt"

parser = ArgumentParser(description="reads System Exclusive patch data (or any binary file) for the \"every path ever\" sheet")
parser.add_argument("-i", "--input", 
                    help="input .syx or other file")
parser.add_argument("-d", "--dir", 
                    help="input whole directory of .syx or other files")
parser.add_argument("-f", "--filetype", 
                    help="(optional, used with --dir) what file extension to scan in the directory/subdirectories")
parser.add_argument("name_length", 
                    help="max character length of the patch name (accepts decimal or hex prefixed with \"0x\")")
parser.add_argument("data_size", 
                    help="how many bytes of data between patches, including the patch names (accepts decimal or hex prefixed with \"0x\")")
parser.add_argument("-s", "--startoffset", default="0x0",
                    help="what offset to start reading patch names from (default: start of file, accepts decimal or hex prefixed with \"0x\")")
parser.add_argument("-e", "--endoffset", 
                    help="what offset to stop reading patches at (default: end of file, accepts decimal or hex prefixed with \"0x\")")
parser.add_argument("-n", "--numbers", action="store_true", 
                    help="(optional) include patch numbers in the output")
parser.add_argument("-r", "--resetat", type=int, 
                    help="(optional) what number to reset to 0 at (i.e. how many patches per bank)")
parser.add_argument("-z", "--zeroes", type=int, choices=[2, 3, 4, 5], default=1, 
                    help="(optional) how many leading zeroes in the patch number (default: 1)")
parser.add_argument("-si", "--startindex", type=int, choices=[0, 1], default=1,
                    help="(optional) whether patch numbers should start at 0 or 1 (default: 1)")
parser.add_argument("-o", "--output", default=defOutput,
                    help=f"output file (default: {defOutput})")
args = parser.parse_args()

# check if only one argument is specified
hasInput = args.input != None
hasDir = args.dir != None
hasFiletype = args.filetype != None

if not hasInput and not hasDir:
    print("error: argument not specified (use --input or --dir)")
    exit()
if hasInput and hasDir:
    print("error: --input cannot be used with --dir")
    exit()
if hasFiletype and not hasDir:
    print("error: --filetype can only be used with --dir")
    exit()

# convert hex offsets to int
def hexInt(num):
    if num == None: return num
    elif num.startswith("0x"): return int(num, 16)
    else: return int(num)

nameLengthConv = hexInt(args.name_length)
dataSizeConv = hexInt(args.data_size)
startOffsetConv = hexInt(args.startoffset)
endOffsetConv = hexInt(args.endoffset)

# clear output file's contents
f = open(args.output, mode="w")
f.write("")

# single file
if hasInput and not hasDir:
    readSysEx(args.input, None, nameLengthConv, dataSizeConv, startOffsetConv, endOffsetConv, args.numbers, args.resetat, args.zeroes, args.startindex, args.output)
    print(f"successfully exported patch names to: {args.output}")

# whole directory + subdirectories
if hasDir and not hasInput:
    for (root,dirs,files) in os.walk(args.dir,topdown=True):
        for i in files:
            inputPath = root+os.sep+i

            # trim full path to just the files in the root folder & subdirectories
            pathLen = len(args.dir)
            pathTrimmed1 = inputPath[pathLen:]

            # remove first slash from path if there is one
            pathTrimmed2 = pathTrimmed1
            if pathTrimmed1 != "" and pathTrimmed1[0] == os.sep: pathTrimmed2 = pathTrimmed1[1:]

            finalPath = " -> ".join(pathTrimmed2.split(os.sep))

            curFile, curFileExt = os.path.splitext(i)
            if curFileExt == args.filetype:
                print(inputPath)
                readSysEx(inputPath, finalPath, nameLengthConv, dataSizeConv, startOffsetConv, endOffsetConv, args.numbers, args.resetat, args.zeroes, args.startindex, args.output)
                
        print(f"successfully exported patch names to: {args.output}")