# hi i wrote this myself :)
# be warned the code might be ass i'm still a beginner
# supports almost all Roland Cloud products, except for:
# any of the FX plugins, EARTH (Electric) Piano, JD-800, and ZENOLOGY
# due to the differing bank formats used by those plugins (they're encrypted or something)
# -stin

import os
import math
from argparse import ArgumentParser

def readCloudBank(fileToRead, bankName, skipBlank, outputFile):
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
                        curPatchNum = f"{chr(65 + math.floor(patchIndex/8))}-{(patchIndex%8)+1}"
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
                        curPatchNum = f"{math.floor(patchIndex/8)+1}-{(patchIndex%8)+1}"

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