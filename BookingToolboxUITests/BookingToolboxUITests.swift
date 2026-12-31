import XCTest

/// Uses the app the way a person would: open it, tap a tool, press the buttons on its page.
/// A page that shows its cheat sheet has loaded its own scripts from inside the app and run them.
final class BookingToolboxUITests: XCTestCase {
    private var app: XCUIApplication!

    override func setUpWithError() throws {
        continueAfterFailure = false
        app = XCUIApplication()
        app.launch()
    }

    func testTheHomeScreenListsTheThreeTools() {
        XCTAssertTrue(app.navigationBars["訂票訂位"].waitForExistence(timeout: 30), "the home screen did not appear")
        for folder in ["restaurant", "train", "hsr"] {
            XCTAssertTrue(app.buttons["tool-" + folder].firstMatch.waitForExistence(timeout: 10), folder)
        }
        keep("1-home")
    }

    func testTheRestaurantPageMakesACheatSheet() {
        useTool("restaurant", heading: "一鍵訂餐廳", sheet: "訂位小抄", picture: "2-restaurant")
    }

    func testTheTrainPageMakesACheatSheet() {
        useTool("train", heading: "台鐵訂票小幫手", sheet: "訂票小抄", picture: "3-train")
    }

    func testTheHighSpeedRailPageMakesACheatSheet() {
        useTool("hsr", heading: "高鐵訂票小幫手", sheet: "訂票小抄", picture: "4-hsr")
    }

    func testTheBackButtonReturnsToTheList() {
        let row = app.buttons["tool-hsr"].firstMatch
        XCTAssertTrue(row.waitForExistence(timeout: 30))
        row.tap()
        XCTAssertTrue(text("高鐵訂票小幫手").waitForExistence(timeout: 60))
        app.navigationBars.buttons.firstMatch.tap()
        XCTAssertTrue(app.buttons["tool-restaurant"].firstMatch.waitForExistence(timeout: 20), "the list did not come back")
    }

    // MARK: - Helpers

    /// Opens a tool, goes to its cheat sheet and back to its first step.
    private func useTool(_ folder: String, heading: String, sheet: String, picture: String) {
        let row = app.buttons["tool-" + folder].firstMatch
        XCTAssertTrue(row.waitForExistence(timeout: 30), "the tool is not on the home screen")
        row.tap()

        XCTAssertTrue(text(heading).waitForExistence(timeout: 60), "the page did not appear")
        let next = button("下一步")
        XCTAssertTrue(next.waitForExistence(timeout: 30), "the page has no 下一步 button")
        keep(picture)

        // Only the page's own script can show the cheat sheet.
        next.tap()
        XCTAssertTrue(text(sheet).waitForExistence(timeout: 30), "the cheat sheet did not appear")
        keep(picture + "-sheet")

        let back = button("上一步")
        XCTAssertTrue(back.waitForExistence(timeout: 10), "the cheat sheet has no 上一步 button")
        back.tap()
        XCTAssertTrue(text(heading).waitForExistence(timeout: 30), "上一步 did not return to the first step")
    }

    /// A piece of text on the web page.
    private func text(_ words: String) -> XCUIElement {
        app.webViews.staticTexts.matching(NSPredicate(format: "label CONTAINS %@", words)).firstMatch
    }

    /// A button on the web page.
    private func button(_ words: String) -> XCUIElement {
        app.webViews.buttons.matching(NSPredicate(format: "label CONTAINS %@", words)).firstMatch
    }

    /// Keeps a picture of the screen with the test results. On the build machine the pictures
    /// are also written to a folder, so the README can show them.
    private func keep(_ name: String) {
        let picture = XCUIScreen.main.screenshot()
        let attachment = XCTAttachment(screenshot: picture)
        attachment.name = name
        attachment.lifetime = .keepAlways
        add(attachment)

        if let folder = ProcessInfo.processInfo.environment["SCREENSHOT_FOLDER"], !folder.isEmpty {
            let file = URL(fileURLWithPath: folder, isDirectory: true).appendingPathComponent(name + ".png")
            try? picture.pngRepresentation.write(to: file)
        }
    }
}
