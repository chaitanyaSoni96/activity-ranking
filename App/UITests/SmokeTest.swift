import XCTest

/// Search, open a place and expand a card, on recorded responses.
final class SmokeTest: XCTestCase {
    @MainActor
    func testSearchToExpandedCard() {
        let fixtures = URL(filePath: #filePath).deletingLastPathComponent().appending(path: "../../ActivityCore/Tests/ActivityCoreTests/Fixtures").standardized
        let app = XCUIApplication()
        app.launchEnvironment = ["RECORDED_RESPONSES": fixtures.path(percentEncoded: false), "RECORDED_PLACE": "newquay"]
        app.launch()

        let field = app.searchFields.firstMatch
        XCTAssertTrue(field.waitForExistence(timeout: 10))
        field.tap()
        field.typeText("Newquay")
        let result = app.staticTexts["England, United Kingdom"].firstMatch
        XCTAssertTrue(result.waitForExistence(timeout: 10))
        result.tap()

        let surfing = app.buttons["card-surfing"]
        XCTAssertTrue(surfing.waitForExistence(timeout: 10))
        XCTAssertTrue(surfing.label.hasPrefix("Number 1, Surfing"), surfing.label)
        XCTAssertEqual(surfing.value as? String, "Collapsed")
        surfing.tap()
        XCTAssertEqual(surfing.value as? String, "Expanded")

        let skiing = app.descendants(matching: .any)["card-skiing"].firstMatch
        XCTAssertTrue(skiing.label.contains("No ski area within 25 km"), skiing.label)
    }
}
