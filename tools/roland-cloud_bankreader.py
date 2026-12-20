# hi i wrote this myself :)
# be warned the code might be ass i'm still a beginner
# supports almost all Roland Cloud products, except for:
# any of the FX plugins, EARTH (Electric) Piano, JD-800, and ZENOLOGY
# due to the differing bank formats used by those plugins (they're encrypted or something)
# -stin

import os
from argparse import ArgumentParser

def readCloudBank(fileToRead, bankName, skipBlank, outputFile):
    # to-do: generate these programmatically instead of using a list
    patchNumList = ["A-1", "A-2", "A-3", "A-4", "A-5", "A-6", "A-7", "A-8",
                    "B-1", "B-2", "B-3", "B-4", "B-5", "B-6", "B-7", "B-8",
                    "C-1", "C-2", "C-3", "C-4", "C-5", "C-6", "C-7", "C-8",
                    "D-1", "D-2", "D-3", "D-4", "D-5", "D-6", "D-7", "D-8",
                    "E-1", "E-2", "E-3", "E-4", "E-5", "E-6", "E-7", "E-8",
                    "F-1", "F-2", "F-3", "F-4", "F-5", "F-6", "F-7", "F-8",
                    "G-1", "G-2", "G-3", "G-4", "G-5", "G-6", "G-7", "G-8",
                    "H-1", "H-2", "H-3", "H-4", "H-5", "H-6", "H-7", "H-8", "blank"]
    
    patchNumList4 =["1-1", "1-2", "1-3", "1-4", "1-5", "1-6", "1-7", "1-8",
                    "2-1", "2-2", "2-3", "2-4", "2-5", "2-6", "2-7", "2-8",
                    "3-1", "3-2", "3-3", "3-4", "3-5", "3-6", "3-7", "3-8",
                    "4-1", "4-2", "4-3", "4-4", "4-5", "4-6", "4-7", "4-8",
                    "5-1", "5-2", "5-3", "5-4", "5-5", "5-6", "5-7", "5-8",
                    "6-1", "6-2", "6-3", "6-4", "6-5", "6-6", "6-7", "6-8",
                    "7-1", "7-2", "7-3", "7-4", "7-5", "7-6", "7-7", "7-8",
                    "8-1", "8-2", "8-3", "8-4", "8-5", "8-6", "8-7", "8-8", "blank"]
    patchIndex = 0
    patchNumType = 0 # 0 = A-1~H-8 (64 patches), 1 = 001-128, 2 = 01-64
                     # 3 = kit 001-128 & pattern 001-128, 4 = 1-1~8-8 (64 patches)

    with open(outputFile, mode="a", encoding="ansi") as out:
        with open(fileToRead, 'rb') as f:
            headerTypeOffset = 0x13 # KoaBankFile00003PG-
            f.seek(headerTypeOffset)
            headerType = f.read(0x3)

            patchNameLength = 0x10 # 16 chars
            patchDataLength = 0x4EFF

            detectedType = ""

            # detect product from bin file header
            match headerType:
                case b'JP4' | b'JP8' | b'SH2':
                    headerOffset = 0x16
                    detectedType = "JUPITER-4/JUPITER-8/SH-2"
                case b'JU6' | b'JX3': # JU60, JX3P
                    headerOffset = 0x17
                    detectedType = "JUNO-60/JX-3P"
                case b'JU1' | b'PRM' | b'SH1': # JU106, PRMRS, SH101
                    headerOffset = 0x18
                    detectedType = "JUNO-106, PROMARS, SH-101"
                case b'SYS':
                    headerType2 = f.read(0x04)
                    if headerType2 == b'TEM8':
                        headerOffset = 0x1A
                        detectedType = "SYSTEM-8"
                    elif headerType2 == b'TEM1':
                        headerOffset = 0x1A
                        patchDataLength = 0x2AB
                        detectedType = "SYSTEM-1"
                    else: # SYS100
                        headerOffset = 0x19
                        detectedType = "SYSTEM-100"
                case b'JV1' | b'XV5': # JV1080, XV5080
                    headerOffset = 0x19
                    detectedType = "JV-1080/XV-5080"
                    patchDataLength = 0x5AD7
                    patchNameLength = 0xC
                    patchNumType = 1
                case b'NEX': # NEX01...NEX10
                    headerOffset = 0x18
                    detectedType = "SRX"
                    patchDataLength = 0x5AD7
                    patchNameLength = 0xC
                    patchNumType = 1
                case b'TB3': # TB303
                    headerOffset = 0x18
                    detectedType = "TB-303"
                    patchDataLength = 0x1223
                    patchNumType = 2
                case b'TR6' | b'TR7' | b'TR8' | b'TR9': # TR606, TR707/TR727, TR808, TR909
                    headerOffset = 0x18
                    detectedType = "TR-606/707/727/808/909"
                    patchDataLength = 0xA61
                    patchNumType = 3
                case b'CR7': # CR78
                    headerOffset = 0x17
                    detectedType = "CR-78"
                    patchDataLength = 0xA61
                    patchNumType = 3
                case b'D50':
                    headerOffset = 0x16
                    detectedType = "D-50"
                    patchDataLength = 0x1D4
                    patchNameLength = 0x12
                    patchNumType = 4
                case _:
                    headerOffset = 0x16

            print(f"type: {headerType.decode("ansi")} ({detectedType}), offset: {hex(headerOffset)}, data length: {hex(patchDataLength)}, name length: {patchNameLength}")
            
            endOfFile = os.path.getsize(fileToRead)
            curOffset = headerOffset

            # add bank name if scanning whole directory
            bankNameTab = bankName+"\t" if bankName is not None else ""

            # add colon after patch number if not jv/xv/srx
            colon = ":" if patchNumType != 1 else ""

            # main loop
            while curOffset < endOfFile:
                f.seek(curOffset)
                curPatchName = f.read(patchNameLength).decode("ansi")
                
                patchPattern = ""
                match patchNumType:
                    case 0: # A-1 ~ H-8 (64 patches, various)
                        curPatchNum = patchNumList[patchIndex]
                    case 1: # 001 ~ 128
                        curPatchNum = format(patchIndex+1, '03')
                    case 2: # PATCH -> 01 ~ 64, PATTERN -> 01 ~ 64 (tb-303)
                        curPatchNum = format((patchIndex%64)+1, '02')
                        patchPattern = "PATCH -> " if patchIndex < 64 else "PATTERN -> "
                        if patchIndex >= 64: patchDataLength = 0x230
                    case 3: # KIT -> 001 ~ 128, PATTERN -> 001 ~ 128 (tr-###)
                        curPatchNum = format((patchIndex%128)+1, '03')
                        patchPattern = "KIT -> " if patchIndex < 128 else "PATTERN -> "
                        if patchIndex >= 128: patchDataLength = 0xBF23
                    case 4: # 1-1 ~ 8-8 (64 patches, d-50)
                        curPatchNum = patchNumList4[patchIndex]

                # skip blank/init patches (patches named "------------")
                if skipBlank and curPatchName == "-"*patchNameLength: 
                    print(f"skipping blank patch: {curPatchNum}: {curPatchName}")
                    curOffset += patchDataLength
                    patchIndex += 1
                    continue

                # write to output file
                out.write(f"{patchPattern}{bankNameTab}{curPatchNum}{colon} {curPatchName.strip()}\n")
                print(f"offset: {hex(curOffset)}, num: {curPatchNum}, name: {curPatchName}")
                
                curOffset += patchDataLength
                patchIndex += 1

output = "rc-paths.txt"

parser = ArgumentParser(description="reads Roland Cloud .bin banks for the \"every path ever\" sheet")
parser.add_argument("-i", "--input", help="single .bin file to read")
parser.add_argument("-d", "--dir", help="directory of .bin files to read")
parser.add_argument("-s", "--skipblank", action="store_true",
                    help="skips empty patches in the bank (ones named \"----------------\")")
args = parser.parse_args()

# check if only one argument is specified
hasInput = args.input != None
hasDir = args.dir != None

if not hasInput and not hasDir:
    print("error: argument not specified (use --input or --dir)")
    exit()
if hasInput and hasDir:
    print("error: --input cannot be used with --dir")
    exit()

# clear output file's contents
f = open(output, mode="w")
f.write("")

# single file
if hasInput and not hasDir:
    readCloudBank(args.input, None, args.skipblank, output)
    print(f"successfully exported patch names to: {output}")

# whole directory (may have to rewrite since it doesn't need to check subdirectories)
if hasDir and not hasInput:
    for (root,dirs,files) in os.walk(args.dir,topdown=True):
        for i in files:
            curFile, curFileExt = os.path.splitext(i)
            if curFileExt == ".bin":
                inputPath = root+os.sep+i
                print(inputPath)
                readCloudBank(inputPath, curFile, args.skipblank, output)