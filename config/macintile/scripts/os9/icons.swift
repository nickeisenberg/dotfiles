// Make the OS 9 theme's bar icons, 16x16, as Mac OS 9's menu bar and
// Control Strip drew them: small icons, one pixel to the menu font's one
// (both shown at 16 points, two screen pixels a pixel on a Retina display).
//
//   apple.png          the rainbow Apple (12x15, from robbiebyrd/classicy)
//   volume.png         the Control Strip's speaker (classicy's 16x16)
//   volume_muted.png   the speaker, a red cross where its waves were
//   battery_full.png   a battery gauge in the speaker's blues: full,
//   battery_half.png   half,
//   battery_low.png    and nearly empty, in red
//   wifi.png           Wi-Fi's fan, in black
//   wifi_off.png       the fan in grey, a red cross by it
//   vpn.png            a padlock, for the work VPN
//   grip.png           the Application menu's grip (20x20, the bar's
//                      height): a white line, four raised dots, a grey
//                      line, as Mac OS 9's at the left of that menu
//
// OS 9 had no 16-pixel battery, Wi-Fi or VPN icon to take (its Control Strip
// drew the first two as modules): those are drawn here, a letter a pixel.
//
// swift icons.swift IN_DIR OUT_DIR
// IN_DIR holds apple.webp and sound.png.

import AppKit

struct RGBA: Equatable { var r, g, b, a: UInt8 }
typealias Image = (w: Int, h: Int, px: [RGBA])

let clear = RGBA(r: 0, g: 0, b: 0, a: 0)
// sRGB in and out: the art's colours exactly, with no conversion
let space = CGColorSpace(name: CGColorSpace.sRGB)!

func load(_ path: String) -> Image {
    guard let image = NSImage(contentsOfFile: path),
          let cg = image.cgImage(forProposedRect: nil, context: nil, hints: nil)
    else { fatalError("can't read \(path)") }
    let w = cg.width, h = cg.height
    var px = [RGBA](repeating: clear, count: w * h)
    px.withUnsafeMutableBytes { buf in
        let ctx = CGContext(
            data: buf.baseAddress, width: w, height: h, bitsPerComponent: 8,
            bytesPerRow: w * 4, space: space,
            bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
        ctx.draw(cg, in: CGRect(x: 0, y: 0, width: w, height: h))
    }
    return (w, h, px)
}

func write(_ img: Image, to path: String) {
    var px = img.px
    let cg: CGImage = px.withUnsafeMutableBytes { buf in
        let ctx = CGContext(
            data: buf.baseAddress, width: img.w, height: img.h,
            bitsPerComponent: 8, bytesPerRow: img.w * 4, space: space,
            bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
        return ctx.makeImage()!
    }
    let rep = NSBitmapImageRep(cgImage: cg)
    try! rep.representation(using: .png, properties: [:])!
        .write(to: URL(fileURLWithPath: path))
    print("ok   \((path as NSString).lastPathComponent)")
}

func rgb(_ hex: UInt32) -> RGBA {
    RGBA(r: UInt8(hex >> 16), g: UInt8(hex >> 8 & 0xff), b: UInt8(hex & 0xff), a: 255)
}

// the Control Strip speaker's colours, and a red
let palette: [Character: RGBA] = [
    "a": rgb(0x000000),  // outline
    "b": rgb(0x6363ce),  // blue, dark
    "c": rgb(0x9c9cff),  // blue
    "d": rgb(0xceceff),  // blue, light
    "e": rgb(0xffffff),
    "f": rgb(0xbdbdbd),  // grey
    "g": rgb(0x999999),  // grey, darker
    "h": rgb(0x888888),  // the grip's dots: dark,
    "i": rgb(0xaaaaaa),  // mid,
    "j": rgb(0xbbbbbb),  // light
    "r": rgb(0xdd0000),  // red
    "p": rgb(0xff9999),  // red, light
    "q": rgb(0xee3333),  // red, mid
    "s": rgb(0xaa0000),  // red, dark
]

/// A picture from rows of letters (`palette`; "." clear), 16x16 unless
/// the rows say otherwise.
func drawn(_ rows: [String]) -> Image {
    let w = rows.first?.count ?? 0
    precondition(rows.allSatisfy { $0.count == w })
    return (w, rows.count, rows.flatMap { $0.map { palette[$0] ?? clear } })
}

/// `img` on a transparent size x size canvas, its top left at (x, y).
func place(_ img: Image, size: Int, x: Int, y: Int) -> Image {
    var out = [RGBA](repeating: clear, count: size * size)
    for j in 0..<img.h { for i in 0..<img.w {
        out[(y + j) * size + x + i] = img.px[j * img.w + i]
    } }
    return (size, size, out)
}

/// `top`'s opaque pixels over `img` (the same size).
func over(_ img: Image, _ top: Image) -> Image {
    var out = img
    for k in 0..<out.px.count where top.px[k].a > 0 { out.px[k] = top.px[k] }
    return out
}

/// `img`, its pixels in columns `xs` taken away.
func cut(_ img: Image, columns xs: ClosedRange<Int>) -> Image {
    var out = img
    for y in 0..<img.h { for x in xs { out.px[y * img.w + x] = clear } }
    return out
}

/// `img`, its opaque pixels in one colour.
func tint(_ img: Image, _ c: Character) -> Image {
    var out = img
    for k in 0..<out.px.count where out.px[k].a > 0 { out.px[k] = palette[c]! }
    return out
}

let args = CommandLine.arguments
let inDir = args[1], outDir = args[2]
func input(_ name: String) -> Image { load("\(inDir)/\(name)") }
func output(_ img: Image, _ name: String) { write(img, to: "\(outDir)/\(name)") }

// the Apple: 12x15, two pixels in, one down
let apple = input("apple.webp")
output(place(apple, size: 16, x: (16 - apple.w) / 2, y: 16 - apple.h), "apple.png")

// a red cross, six pixels square, at the right
let cross = drawn([
    "................",
    "................",
    "................",
    "................",
    "................",
    "..........r....r",
    "...........r..r.",
    "............rr..",
    "............rr..",
    "...........r..r.",
    "..........r....r",
    "................",
    "................",
    "................",
    "................",
    "................",
])

// the speaker: the Control Strip's; muted, the cross for its waves
let volume = input("sound.png")
output(volume, "volume.png")
output(over(cut(volume, columns: 10...15), cross), "volume_muted.png")

// the battery: a gauge lying down, its knob at the right; F the charge
let gauge = [
    "................",
    "................",
    "................",
    "................",
    "aaaaaaaaaaaaaa..",
    "aeeeeeeeeeeeea..",
    "aeFFFFFFFFFFeaaa",
    "aeFFFFFFFFFFeafa",
    "aeFFFFFFFFFFeafa",
    "aeFFFFFFFFFFeaaa",
    "aeeeeeeeeeeeea..",
    "aaaaaaaaaaaaaa..",
    "................",
    "................",
    "................",
    "................",
]
/// The gauge filled `n` columns of 10: blue (light, mid, mid, dark, top
/// to bottom), or red.
func battery(_ n: Int, red: Bool = false) -> Image {
    let shades: [Character] = red ? ["p", "q", "q", "s"] : ["d", "c", "c", "b"]
    return drawn(gauge.enumerated().map { y, row in
        String(row.enumerated().map { x, ch -> Character in
            guard ch == "F" else { return ch }
            return x - 2 < n ? shades[y - 6] : "e"
        })
    })
}
output(battery(10), "battery_full.png")
output(battery(5), "battery_half.png")
output(battery(3, red: true), "battery_low.png")

// Wi-Fi: three arcs over a point, two pixels thick, as the speaker's
// black
let fan = drawn([
    "................",
    "................",
    "................",
    "....aaaaaaaa....",
    "..aaaaaaaaaaaa..",
    ".aaa........aaa.",
    "aa............aa",
    ".....aaaaaa.....",
    "...aaaaaaaaaa...",
    "..aaa......aaa..",
    "................",
    "......aaaa......",
    ".....aaaaaa.....",
    ".......aa.......",
    "................",
    "................",
])
output(fan, "wifi.png")
// off: grey, the cross moved down into its empty lower right corner
let low = (16, 16, Array(repeating: clear, count: 16 * 5) + cross.px.dropLast(16 * 5))
output(over(tint(fan, "g"), low), "wifi_off.png")

// the VPN: a padlock, its body in the speaker's blues, a keyhole
output(drawn([
    "................",
    "................",
    "......aaaa......",
    ".....aa..aa.....",
    ".....a....a.....",
    ".....a....a.....",
    ".....a....a.....",
    "...aaaaaaaaaa...",
    "...adddddddda...",
    "...acccaaccca...",
    "...acccaaccca...",
    "...abbbbbbbba...",
    "...aaaaaaaaaa...",
    "................",
    "................",
    "................",
]), "vpn.png")

// the Application menu's grip, the bar's 20 rows: Mac OS 9's, pixel for
// pixel (its menu bar is 20 high; the grip's rows 1-17)
// a dot, raised: dark at its top left, white at its bottom right
let dot = ["hi", "je"]
var grip = [String](repeating: String(repeating: ".", count: 20), count: 20)
for y in 1...17 {
    var row = Array(grip[y])
    row[7] = "e"  // the white line
    row[12] = "g"  // the grey one
    if [4, 5, 7, 8, 10, 11, 13, 14].contains(y) {  // four dots
        let d = Array(dot[(y - 4) % 3])
        row[9] = d[0]
        row[10] = d[1]
    }
    grip[y] = String(row)
}
output(drawn(grip), "grip.png")
