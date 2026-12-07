// PDF 도우미: 쪽별 텍스트 추출과 JPG 렌더링 (macOS PDFKit 사용, 추가 설치 없음)
//
//   swift tools/pdftool.swift text <pdf>                 → 쪽마다 "=== PAGE n ===" 뒤에 텍스트 출력
//   swift tools/pdftool.swift render <pdf> <out-prefix> <쪽,쪽,...> [폭=1500]
//                                                        → <out-prefix>-p<n>.jpg 저장
import Foundation
import PDFKit
import AppKit

func fail(_ msg: String) -> Never {
    FileHandle.standardError.write((msg + "\n").data(using: .utf8)!)
    exit(1)
}

let args = CommandLine.arguments
guard args.count >= 3 else { fail("usage: pdftool.swift text|render <pdf> ...") }
let url = URL(fileURLWithPath: args[2])
guard let doc = PDFDocument(url: url) else { fail("cannot open \(args[2])") }

switch args[1] {
case "text":
    for i in 0..<doc.pageCount {
        print("=== PAGE \(i + 1) ===")
        print(doc.page(at: i)?.string ?? "")
    }
case "render":
    guard args.count >= 5 else { fail("usage: render <pdf> <out-prefix> <pages> [width]") }
    let prefix = args[3]
    let pages = args[4].split(separator: ",").compactMap { Int($0) }
    let width = args.count >= 6 ? CGFloat(Double(args[5]) ?? 1500) : 1500
    for n in pages {
        guard n >= 1, n <= doc.pageCount, let page = doc.page(at: n - 1) else { fail("no page \(n)") }
        let box = page.bounds(for: .mediaBox)
        let scale = width / box.width
        let size = CGSize(width: width, height: (box.height * scale).rounded())
        guard let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int(size.width), pixelsHigh: Int(size.height),
                                         bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
                                         colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0),
              let ctx = NSGraphicsContext(bitmapImageRep: rep) else { fail("bitmap failed") }
        let cg = ctx.cgContext
        cg.setFillColor(NSColor.white.cgColor)
        cg.fill(CGRect(origin: .zero, size: size))
        cg.scaleBy(x: scale, y: scale)
        page.draw(with: .mediaBox, to: cg)
        guard let jpg = rep.representation(using: .jpeg, properties: [.compressionFactor: 0.82]) else { fail("jpeg failed") }
        let out = "\(prefix)-p\(n).jpg"
        do { try jpg.write(to: URL(fileURLWithPath: out)) } catch { fail("write failed: \(out)") }
        print(out)
    }
case "crop":
    // crop <pdf> <찾을글자|대체글자|...> <out.jpg> [폭=900]
    // 검색 결과에서 내 블로그 이름이 나온 자리를 중심으로 잘라 썸네일을 만들어요.
    guard args.count >= 5 else { fail("usage: crop <pdf> <needles> <out> [width]") }
    let needles = args[3].split(separator: "|").map(String.init)
    let out = args[4]
    let width = args.count >= 6 ? CGFloat(Double(args[5]) ?? 900) : 900
    var found: PDFSelection? = nil
    for n in needles where found == nil {
        found = doc.findString(n, withOptions: [.caseInsensitive]).first
    }
    guard let sel = found, let page = sel.pages.first else { fail("not found") }
    let box = page.bounds(for: .mediaBox)
    let hit = sel.bounds(for: page)
    // 글자 높이를 단위로 써요 (한 장에 여러 쪽을 모아 인쇄한 PDF도 같은 비율로 잘리게)
    let u = max(hit.height, 2.5)
    // "blog.naver.com › 아이디" 줄에서 찾았으면 왼쪽으로 더 넓게
    let pre = sel.copy() as! PDFSelection
    pre.extend(atStart: 4)
    let urlStyle = (pre.string ?? "").contains("›")
    // 결과 카드 한 개(이름·제목·본문·사진)가 16:10.6 비율로 들어오게 (PDF 좌표는 아래가 0)
    let left = max(box.minX, hit.minX - (urlStyle ? 16 : 4.5) * u)
    let right = min(box.maxX, left + 40 * u)
    let top = min(box.maxY, hit.maxY + 2.2 * u)
    // 아래로 쪽이 끝나도 비율은 그대로 두고, 모자란 부분은 다음 쪽 윗부분을 이어 붙여요
    let bottom = top - (right - left) / 1.5
    let rect = CGRect(x: left, y: bottom, width: right - left, height: top - bottom)
    let lowEdge = box.minY + 30, highEdge = box.maxY - 30  // 크롬 인쇄 머리글·바닥글 자리
    let scale = width / rect.width
    let size = CGSize(width: width, height: (rect.height * scale).rounded())
    guard let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int(size.width), pixelsHigh: Int(size.height),
                                     bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
                                     colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0),
          let ctx = NSGraphicsContext(bitmapImageRep: rep) else { fail("bitmap failed") }
    let cg = ctx.cgContext
    cg.setFillColor(NSColor.white.cgColor)
    cg.fill(CGRect(origin: .zero, size: size))
    cg.scaleBy(x: scale, y: scale)
    cg.translateBy(x: -rect.minX, y: -rect.minY)
    // 크롬 인쇄 머리글·바닥글(날짜, 주소, 쪽 번호)은 빼고 그려요 → 결과가 쪽 끝에 걸려도 주소가 안 찍혀요
    cg.saveGState()
    cg.clip(to: CGRect(x: box.minX, y: lowEdge, width: box.width, height: highEdge - lowEdge))
    page.draw(with: .mediaBox, to: cg)
    cg.restoreGState()
    let pi = doc.index(for: page)
    if bottom < lowEdge, pi + 1 < doc.pageCount, let next = doc.page(at: pi + 1) {
        cg.saveGState()
        cg.clip(to: CGRect(x: box.minX, y: bottom, width: box.width, height: lowEdge - bottom))
        cg.translateBy(x: 0, y: lowEdge - highEdge)
        next.draw(with: .mediaBox, to: cg)
        cg.restoreGState()
    }
    // 내 블로그 이름에 형광펜 표시
    cg.setBlendMode(.multiply)
    cg.setFillColor(NSColor(calibratedRed: 1.0, green: 0.93, blue: 0.45, alpha: 1).cgColor)
    let mark = hit.insetBy(dx: -0.35 * u, dy: -0.3 * u)
    cg.addPath(CGPath(roundedRect: mark, cornerWidth: 0.3 * u, cornerHeight: 0.3 * u, transform: nil))
    cg.fillPath()
    guard let jpg = rep.representation(using: .jpeg, properties: [.compressionFactor: 0.85]) else { fail("jpeg failed") }
    do { try jpg.write(to: URL(fileURLWithPath: out)) } catch { fail("write failed: \(out)") }
    print("\(out) page=\(doc.index(for: page) + 1)")
default:
    fail("unknown command \(args[1])")
}
