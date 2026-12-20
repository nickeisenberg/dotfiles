// Shrink icons from gsnoopy/react-old-icons back to their original
// pixels: each PNG there is an old 32px icon blown up (8x, a whole
// number) on a 540x500 canvas. This finds the picture, the size of one
// original pixel (the common divisor of its runs of equal pixels), takes
// one sample from the middle of each, and centres the result in a
// SIZExSIZE PNG, grown a whole number of times if it was smaller (a
// 16px icon: twice). An icon blown up by a fraction is resampled to fit.
//
// swift win95_icons.swift SIZE OUT_DIR IN.png...

import AppKit

struct RGBA: Equatable { var r, g, b, a: UInt8 }

func pixels(_ path: String) -> (w: Int, h: Int, px: [RGBA])? {
    guard let image = NSImage(contentsOfFile: path),
          let cg = image.cgImage(forProposedRect: nil, context: nil, hints: nil)
    else { return nil }
    let w = cg.width, h = cg.height
    var px = [RGBA](repeating: RGBA(r: 0, g: 0, b: 0, a: 0), count: w * h)
    px.withUnsafeMutableBytes { buf in
        let ctx = CGContext(
            data: buf.baseAddress, width: w, height: h, bitsPerComponent: 8,
            bytesPerRow: w * 4, space: CGColorSpaceCreateDeviceRGB(),
            bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
        ctx.draw(cg, in: CGRect(x: 0, y: 0, width: w, height: h))
    }
    return (w, h, px)
}

func gcd(_ a: Int, _ b: Int) -> Int { b == 0 ? a : gcd(b, a % b) }

func shrink(_ path: String, size: Int) -> [RGBA]? {
    guard let (w, h, px) = pixels(path) else { return nil }
    // the picture's box: where anything is opaque
    var x0 = w, y0 = h, x1 = -1, y1 = -1
    for y in 0..<h { for x in 0..<w where px[y * w + x].a > 0 {
        x0 = min(x0, x); x1 = max(x1, x); y0 = min(y0, y); y1 = max(y1, y)
    } }
    guard x1 >= x0 else { return nil }
    let bw = x1 - x0 + 1, bh = y1 - y0 + 1
    // one original pixel: the divisor of every run of equal pixels
    var k = 0
    for y in y0...y1 {
        var run = 1
        for x in (x0 + 1)...max(x0 + 1, x1) where x <= x1 {
            if px[y * w + x] == px[y * w + x - 1] { run += 1 }
            else { k = gcd(k, run); run = 1 }
        }
        k = gcd(k, run)
    }
    for x in x0...x1 {
        var run = 1
        for y in (y0 + 1)...max(y0 + 1, y1) where y <= y1 {
            if px[y * w + x] == px[(y - 1) * w + x] { run += 1 }
            else { k = gcd(k, run); run = 1 }
        }
        k = gcd(k, run)
    }
    var sw = bw / max(k, 1), sh = bh / max(k, 1)
    var step = Double(max(k, 1))
    if k < 2 || sw > size || sh > size {  // not whole pixels: fit it
        step = Double(max(bw, bh)) / Double(size)
        sw = min(size, Int((Double(bw) / step).rounded()))
        sh = min(size, Int((Double(bh) / step).rounded()))
    }
    // a small original (16px): whole times bigger, to fill the size
    let grow = max(1, size / max(sw, sh))
    if grow > 1 { step /= Double(grow); sw *= grow; sh *= grow }
    var out = [RGBA](repeating: RGBA(r: 0, g: 0, b: 0, a: 0), count: size * size)
    let ox = (size - sw) / 2, oy = (size - sh) / 2
    for j in 0..<sh { for i in 0..<sw {
        let sx = min(x1, x0 + Int((Double(i) + 0.5) * step))
        let sy = min(y1, y0 + Int((Double(j) + 0.5) * step))
        out[(oy + j) * size + ox + i] = px[sy * w + sx]
    } }
    return out
}

func write(_ px: [RGBA], size: Int, to path: String) {
    var px = px
    let cg: CGImage = px.withUnsafeMutableBytes { buf in
        let ctx = CGContext(
            data: buf.baseAddress, width: size, height: size,
            bitsPerComponent: 8, bytesPerRow: size * 4,
            space: CGColorSpaceCreateDeviceRGB(),
            bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
        return ctx.makeImage()!
    }
    let rep = NSBitmapImageRep(cgImage: cg)
    try! rep.representation(using: .png, properties: [:])!
        .write(to: URL(fileURLWithPath: path))
}

let args = CommandLine.arguments
let size = Int(args[1])!, outDir = args[2]
for path in args.dropFirst(3) {
    let name = (path as NSString).lastPathComponent
    if let px = shrink(path, size: size) {
        write(px, size: size, to: (outDir as NSString).appendingPathComponent(name))
        print("ok   \(name)")
    } else {
        print("FAIL \(name)")
    }
}
