import XCTest
@testable import BookingToolbox

/// The list of tools and the pages that were put inside the app.
final class ToolListTests: XCTestCase {
    func testTheListHasTheThreeToolsInOrder() {
        XCTAssertEqual(Tool.all.map(\.folder), ["restaurant", "train", "hsr"])
    }

    func testEveryToolHasANameAndALineAboutIt() {
        for tool in Tool.all {
            XCTAssertFalse(tool.title.isEmpty, tool.folder)
            XCTAssertFalse(tool.subtitle.isEmpty, tool.folder)
        }
    }

    func testEveryToolHasItsPageInsideTheApp() throws {
        XCTAssertFalse(Tool.all.isEmpty)
        for tool in Tool.all {
            let page = try XCTUnwrap(tool.page, "\(tool.folder): index.html is not in the app")
            let folder = page.deletingLastPathComponent()
            for name in ["index.html", "app.js", "app.css", "booking.js"] {
                let file = folder.appendingPathComponent(name).path
                XCTAssertTrue(FileManager.default.fileExists(atPath: file), "\(tool.folder)/\(name) is not in the app")
            }
            XCTAssertNotNil(tool.icon, "\(tool.folder): icon-180.png is not in the app")
        }
    }

    func testABundleWithoutTheListGivesNoTools() {
        XCTAssertEqual(Tool.load(from: Bundle(for: ToolListTests.self)), [])
    }
}

/// Which links stay in the app, which go outside and which are refused.
final class LinkPolicyTests: XCTestCase {
    private let pages = URL(fileURLWithPath: "/app/Web/train", isDirectory: true)

    private func decide(_ text: String) throws -> LinkPolicy.Decision {
        LinkPolicy.decide(try XCTUnwrap(URL(string: text), text), pages: pages)
    }

    func testThePageAndItsOwnFilesShowInsideTheApp() throws {
        XCTAssertEqual(try decide("file:///app/Web/train/index.html"), .showHere)
        XCTAssertEqual(try decide("file:///app/Web/train/index.html#sheet"), .showHere)
        XCTAssertEqual(try decide("file:///app/Web/train/data.js"), .showHere)
        XCTAssertEqual(try decide("FILE:///app/Web/train/app.css"), .showHere)
    }

    func testFilesOutsideThePageFolderAreRefused() throws {
        XCTAssertEqual(try decide("file:///app/Web/hsr/index.html"), .refuse)
        XCTAssertEqual(try decide("file:///app/Web/train/../hsr/index.html"), .refuse)
        XCTAssertEqual(try decide("file:///app/Web/trainer/index.html"), .refuse)
        XCTAssertEqual(try decide("file:///app/Tools.json"), .refuse)
        XCTAssertEqual(try decide("file:///etc/hosts"), .refuse)
    }

    func testBookingSitesAndPhoneNumbersOpenOutsideTheApp() throws {
        XCTAssertEqual(try decide("https://www.railway.gov.tw/tra-tip-web/tip/tip001/tip121/query"), .openOutside)
        XCTAssertEqual(try decide("https://irs.thsrc.com.tw/IMINT/?locale=tw"), .openOutside)
        XCTAssertEqual(try decide("tel:0223456789"), .openOutside)
    }

    func testEverythingElseIsRefused() throws {
        for text in ["http://example.com/", "javascript:alert(1)", "data:text/html,hi", "about:blank",
                     "line://ti/p/example", "ftp://example.com/file", "sms:0223456789"] {
            XCTAssertEqual(try decide(text), .refuse, text)
        }
    }
}

/// The web view really asks before it follows a link.
final class PageViewTests: XCTestCase {
    /// WebKit looks these methods up by their Objective-C names. A method with a slightly different
    /// shape would compile, never be called, and every link would then open inside the app.
    @MainActor
    func testTheWebViewFindsTheMethodsThatDecideAboutLinks() {
        let coordinator = PageView.Coordinator(folder: URL(fileURLWithPath: "/app/Web/train", isDirectory: true))
        for name in ["webView:decidePolicyForNavigationAction:decisionHandler:",
                     "webView:createWebViewWithConfiguration:forNavigationAction:windowFeatures:"] {
            XCTAssertTrue(coordinator.responds(to: NSSelectorFromString(name)), name)
        }
    }
}
