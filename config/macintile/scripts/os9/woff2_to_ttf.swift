// Rewrite a WOFF2 font as a TrueType one. macOS reads WOFF2 but does not
// install it from ~/Library/Fonts: this copies each of the font's tables,
// as CoreText decodes them, into a plain sfnt file.
//
// swift woff2_to_ttf.swift IN.woff2 OUT.ttf

import CoreText
import Foundation

let args = CommandLine.arguments
let url = URL(fileURLWithPath: args[1]) as CFURL
guard let descs = CTFontManagerCreateFontDescriptorsFromURL(url)
        as? [CTFontDescriptor], let desc = descs.first
else { fatalError("can't read \(args[1])") }
let font = CTFontCreateWithFontDescriptor(desc, 12, nil)
// the array holds the tags themselves, in place of pointers
let list = CTFontCopyAvailableTables(font, [])!
let tags = (0..<CFArrayGetCount(list)).map {
    UInt32(UInt(bitPattern: CFArrayGetValueAtIndex(list, $0)))
}.sorted()

func be32(_ v: UInt32) -> [UInt8] {
    [UInt8(v >> 24), UInt8(v >> 16 & 0xff), UInt8(v >> 8 & 0xff), UInt8(v & 0xff)]
}
func be16(_ v: Int) -> [UInt8] { [UInt8(v >> 8 & 0xff), UInt8(v & 0xff)] }
func checksum(_ d: [UInt8]) -> UInt32 {
    var sum: UInt32 = 0, i = 0
    while i < d.count {
        var word: UInt32 = 0
        for k in 0..<4 { word = word << 8 | UInt32(i + k < d.count ? d[i + k] : 0) }
        sum = sum &+ word
        i += 4
    }
    return sum
}

let head = 0x6865_6164 as UInt32  // 'head'
var tables = tags.map { tag -> (UInt32, [UInt8]) in
    let data = CTFontCopyTable(font, tag, []) as Data? ?? Data()
    var bytes = [UInt8](data)
    if tag == head, bytes.count >= 12 {  // checkSumAdjustment: 0 for now
        bytes.replaceSubrange(8..<12, with: [0, 0, 0, 0])
    }
    return (tag, bytes)
}

// the header: TrueType, the table count and its search fields
let n = tables.count
var power = 1, log2 = 0
while power * 2 <= n { power *= 2; log2 += 1 }
var out: [UInt8] = be32(0x0001_0000) + be16(n) + be16(power * 16)
    + be16(log2) + be16(n * 16 - power * 16)
var offset = 12 + 16 * n
var body: [UInt8] = []
var headAt = -1
for (tag, bytes) in tables {
    if tag == head { headAt = offset }
    out += be32(tag) + be32(checksum(bytes)) + be32(UInt32(offset))
        + be32(UInt32(bytes.count))
    var padded = bytes
    while padded.count % 4 != 0 { padded.append(0) }
    body += padded
    offset += padded.count
}
out += body
if headAt >= 0 {  // the whole file's checksum, as 'head' wants it
    let adjust = 0xB1B0_AFBA &- checksum(out)
    out.replaceSubrange(headAt + 8..<headAt + 12, with: be32(adjust))
}
try! Data(out).write(to: URL(fileURLWithPath: args[2]))
print("ok   \((args[2] as NSString).lastPathComponent)")
