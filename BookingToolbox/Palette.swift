import SwiftUI
import UIKit

/// The colours the three pages use (see app.css in each page), so the home screen looks like part of them.
enum Palette {
    static let paper = colour(245, 240, 230)   // #F5F0E6, the background
    static let card = colour(251, 248, 241)    // #FBF8F1, a box on the background
    static let sand = colour(235, 227, 211)    // #EBE3D3, the line around a box
    static let ink = colour(38, 35, 30)        // #26231E, the text
    static let muted = colour(107, 101, 90)    // #6B655A, the small text
    static let clay = colour(176, 79, 44)      // #B04F2C, the buttons

    /// The background again, for the parts of the screen that UIKit draws.
    static let paperForUIKit = UIColor(red: 245.0 / 255.0, green: 240.0 / 255.0, blue: 230.0 / 255.0, alpha: 1.0)

    private static func colour(_ red: Double, _ green: Double, _ blue: Double) -> Color {
        Color(red: red / 255.0, green: green / 255.0, blue: blue / 255.0)
    }
}
