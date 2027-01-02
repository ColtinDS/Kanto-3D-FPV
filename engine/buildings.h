/* English FR/LG exterior strips. Coordinates use the unpadded map.
 * A strip can span attached buildings sharing a roof. The back samples
 * a specific door-free column in the original tileset. The optional
 * pixel locks the sample for narrow trim. Only real north entrances
 * repeat the front door. Shared border strips use local coordinates.
 * Fields: area, left, front row, width, height in pixels, wall column,
 * pixel (0 = full bay, 13 = mirror left half, 14 = pair,
 * 15 = half-tile shift), rear entrance (1-based or 0).
 */
// The compiler groups these declarations by area and shares identical profiles.
    // Pallet
    SITE(0, 5, 7, 5, 72, 2, 14, 0),
    SITE(0, 14, 7, 5, 72, 2, 14, 0),
    SITE(0, 13, 13, 7, 72, 1, 0, 0),
    // Viridian
    SITE(1, 33, 10, 6, 79, 4, 6, 0),
    SITE(1, 24, 11, 5, 56, 2, 13, 0),
    SITE(1, 24, 18, 5, 56, 2, 13, 0),
    SITE(1, 34, 19, 4, 62, 3, 13, 0),
    SITE(1, 24, 26, 5, 70, 4, 13, 0),
    // Pewter
    SITE(2, 23, 4, 5, 63, 3, 0, 0),
    SITE(2, 32, 11, 5, 54, 3, 0, 0),
    SITE(2, 12, 16, 7, 79, 5, 6, 0),
    SITE(2, 26, 18, 4, 62, 3, 13, 0),
    SITE(2, 15, 25, 5, 70, 4, 13, 0),
    SITE(2, 8, 30, 5, 54, 3, 0, 0),
    // Cerulean
    SITE(3, 8, 11, 7, 56, 4, 14, 3),
    SITE(3, 15, 11, 6, 56, 1, 3, 0),
    SITE(3, 28, 11, 7, 56, 4, 14, 4),
    SITE(3, 13, 17, 7, 56, 4, 14, 0),
    SITE(3, 20, 19, 5, 70, 4, 13, 0),
    // The lower half of the window bay is grass. Use the solid return
    // just east of the Gym entrance for the side and rear walls.
    SITE(3, 28, 21, 7, 79, 4, 1, 0),
    SITE(3, 12, 28, 4, 90, 0, 10, 0),
    SITE(3, 21, 28, 6, 56, 1, 3, 0),
    SITE(3, 27, 28, 4, 62, 3, 13, 0),
    // Cerulean's two window-only homes also need a fixed roof line.
    // The eastern fence must never become the bottom row of the facade.
    SITE(3, 38, 10, 6, 54, 1, 14, 0),
    SITE(3, 31, 28, 5, 54, 1, 14, 0),
    // Lavender
    SITE(4, 4, 5, 5, 70, 4, 13, 0),
    SITE(4, 8, 11, 5, 56, 3, 15, 0),
    SITE(4, 18, 15, 4, 62, 3, 13, 0),
    SITE(4, 3, 16, 5, 56, 3, 15, 0),
    SITE(4, 8, 16, 5, 56, 3, 15, 0),
    // Vermilion
    SITE(5, 8, 6, 5, 54, 3, 15, 0),
    SITE(5, 13, 6, 5, 70, 4, 13, 0),
    SITE(5, 18, 6, 4, 54, 2, 15, 0),
    SITE(5, 25, 6, 5, 54, 3, 15, 0),
    SITE(5, 11, 17, 5, 56, 2, 14, 0),
    SITE(5, 18, 17, 4, 54, 2, 15, 0),
    SITE(5, 27, 17, 4, 62, 3, 13, 0),
    SITE(5, 27, 24, 4, 54, 2, 15, 0),
    SITE(5, 11, 25, 7, 79, 5, 6, 0),
    // Celadon
    SITE(6, 4, 11, 5, 119, 0, 15, 0),
    SITE(6, 18, 11, 7, 119, 0, 15, 0),
    SITE(6, 27, 11, 7, 119, 0, 15, 4),
    SITE(6, 34, 11, 12, 71, 0, 15, 0),
    SITE(6, 46, 11, 5, 70, 4, 13, 0),
    SITE(6, 9, 14, 9, 150, 4, 0, 0),
    SITE(6, 24, 18, 6, 40, 3, 14, 0),
    SITE(6, 38, 20, 3, 62, 0, 12, 0),
    SITE(6, 31, 21, 7, 78, 1, 0, 0),
    SITE(6, 44, 21, 8, 71, 0, 15, 0),
    SITE(6, 66, 24, 4, 63, 2, 0, 0),
    SITE(6, 4, 29, 4, 69, 0, 15, 0),
    SITE(6, 16, 29, 8, 71, 0, 15, 0),
    SITE(6, 32, 29, 12, 71, 0, 15, 0),
    SITE(6, 44, 29, 8, 71, 0, 15, 0),
    SITE(6, 8, 30, 8, 79, 5, 0, 0),
    SITE(6, 20, 34, 4, 79, 0, 15, 0),
    // Fuchsia
    SITE(7, 22, 5, 6, 79, 4, 6, 0),
    SITE(7, 9, 15, 4, 62, 3, 13, 0),
    SITE(7, 26, 16, 6, 72, 4, 0, 0),
    SITE(7, 13, 31, 5, 56, 2, 15, 0),
    SITE(7, 18, 31, 5, 56, 2, 15, 0),
    SITE(7, 23, 31, 5, 70, 4, 13, 0),
    SITE(7, 32, 31, 5, 56, 2, 15, 0),
    SITE(7, 37, 31, 5, 56, 2, 15, 3),
    SITE(7, 6, 32, 7, 79, 5, 6, 0),
    // Cinnabar
    // The fifth band is the walkable roof on Route 21, just north of the seam.
    SITE(8, 5, 3, 7, 80, 1, 8, 0),
    SITE(8, 17, 4, 6, 79, 4, 6, 0),
    SITE(8, 5, 9, 7, 63, 4, 15, 0),
    SITE(8, 12, 11, 5, 70, 4, 13, 0),
    SITE(8, 17, 11, 4, 62, 3, 13, 0),
    // Indigo Plateau
    SITE(9, 7, 6, 9, 110, 1, 8, 0),
    // Saffron
    SITE(10, 50, 11, 4, 61, 0, 15, 0),
    SITE(10, 37, 12, 6, 72, 1, 0, 0),
    SITE(10, 43, 12, 7, 79, 5, 6, 0),
    SITE(10, 17, 14, 12, 71, 0, 15, 0),
    SITE(10, 18, 21, 4, 71, 0, 15, 0),
    SITE(10, 22, 21, 4, 56, 0, 15, 0),
    SITE(10, 26, 21, 3, 71, 0, 10, 0),
    SITE(10, 38, 21, 4, 62, 3, 13, 0),
    SITE(10, 42, 21, 4, 56, 0, 15, 0),
    SITE(10, 46, 21, 4, 71, 2, 15, 0),
    SITE(10, 19, 30, 10, 89, 1, 14, 0),
    SITE(10, 29, 30, 9, 231, 2, 0, 0),
    SITE(10, 38, 30, 10, 89, 1, 14, 0),
    SITE(10, 18, 38, 4, 71, 0, 15, 0),
    SITE(10, 22, 38, 5, 70, 4, 13, 0),
    SITE(10, 27, 38, 4, 56, 0, 15, 0),
    SITE(10, 31, 38, 8, 71, 0, 15, 0),
    SITE(10, 41, 38, 9, 71, 5, 15, 0),
    SITE(10, 19, 44, 12, 55, 0, 15, 0),
    SITE(10, 39, 44, 12, 55, 0, 15, 0),
    // Saffron (alternate layout)
    // Keep the east roof/tree join inside the wall strip in the smaller layout.
    SITE(11, 40, 4, 4, 61, 0, 15, 0),
    SITE(11, 27, 5, 6, 72, 1, 0, 0),
    SITE(11, 33, 5, 7, 79, 5, 6, 0),
    SITE(11, 7, 7, 12, 71, 0, 15, 0),
    SITE(11, 8, 14, 4, 71, 0, 15, 0),
    SITE(11, 12, 14, 4, 56, 0, 15, 0),
    SITE(11, 16, 14, 3, 71, 0, 10, 0),
    SITE(11, 28, 14, 4, 62, 3, 13, 0),
    SITE(11, 32, 14, 4, 56, 0, 15, 0),
    SITE(11, 36, 14, 4, 71, 2, 15, 0),
    SITE(11, 9, 23, 10, 89, 1, 14, 0),
    SITE(11, 19, 23, 9, 231, 2, 0, 0),
    SITE(11, 28, 23, 10, 89, 1, 14, 0),
    SITE(11, 8, 31, 4, 71, 0, 15, 0),
    SITE(11, 12, 31, 5, 70, 4, 13, 0),
    SITE(11, 17, 31, 4, 56, 0, 15, 0),
    SITE(11, 21, 31, 8, 71, 0, 15, 0),
    SITE(11, 31, 31, 9, 71, 5, 15, 0),
    SITE(11, 9, 37, 12, 55, 0, 15, 0),
    SITE(11, 29, 37, 12, 55, 0, 15, 0),
    // Sevii Islands
    SITE(12, 11, 5, 7, 79, 1, 8, 0),
    SITE(12, 18, 9, 5, 56, 2, 14, 0),
    SITE(12, 7, 11, 5, 56, 2, 14, 0),
    // Sevii Islands
    SITE(13, 19, 7, 5, 70, 4, 13, 0),
    SITE(13, 32, 9, 5, 56, 2, 14, 0),
    SITE(13, 37, 9, 5, 63, 3, 11, 0),
    // Sevii Islands
    SITE(14, 3, 6, 5, 56, 2, 14, 0),
    SITE(14, 11, 6, 5, 56, 2, 14, 0),
    SITE(14, 11, 12, 5, 56, 2, 14, 0),
    SITE(14, 16, 12, 4, 62, 3, 13, 0),
    SITE(14, 12, 19, 5, 56, 2, 14, 0),
    SITE(14, 12, 27, 5, 70, 4, 13, 0),
    SITE(14, 2, 31, 5, 56, 2, 14, 0),
    // Sevii Islands
    SITE(15, 11, 13, 4, 55, 2, 15, 0),
    SITE(15, 24, 14, 5, 56, 2, 14, 0),
    SITE(15, 16, 20, 5, 70, 4, 13, 0),
    SITE(15, 32, 23, 5, 56, 2, 14, 0),
    SITE(15, 20, 26, 4, 62, 3, 13, 0),
    SITE(15, 24, 26, 5, 56, 2, 14, 0),
    // Sevii Islands
    SITE(16, 11, 6, 5, 56, 2, 14, 0),
    SITE(16, 16, 6, 5, 70, 4, 13, 0),
    SITE(16, 21, 9, 5, 56, 2, 14, 0),
    // Sevii Islands
    SITE(17, 10, 3, 5, 70, 4, 13, 0),
    SITE(17, 3, 9, 4, 62, 3, 13, 0),
    SITE(17, 10, 9, 5, 56, 2, 14, 0),
    // Sevii Islands
    SITE(18, 9, 11, 5, 70, 4, 13, 0),
    SITE(18, 18, 11, 4, 62, 3, 13, 0),
    SITE(18, 15, 17, 5, 56, 2, 14, 0),
    // Route 2
    SITE(20, 14, 22, 5, 47, 1, 14, 0),
    SITE(20, 21, 90, 6, 79, 4, 6, 0),
    // Route 4
    SITE(22, 10, 5, 5, 70, 4, 13, 0),
    // Route 5
    SITE(23, 21, 25, 5, 72, 3, 10, 0),
    SITE(23, 30, 31, 4, 63, 2, 0, 0),
    // Route 6
    SITE(24, 18, 13, 4, 63, 2, 0, 0),
    SITE(24, -4, 46, 4, 54, 2, 0, 0),
    SITE(24, 1, 46, 5, 70, 4, 13, 0),
    // Route 7
    SITE(25, 6, 14, 4, 63, 2, 0, 0),
    // Route 8
    SITE(26, 12, 4, 4, 56, 2, 0, 0),
    SITE(26, 76, 5, 5, 70, 4, 13, 0),
    SITE(26, 75, 16, 5, 56, 3, 15, 0),
    // Route 10
    SITE(28, 11, 20, 5, 70, 4, 13, 0),
    SITE(28, 3, 40, 9, 100, 1, 0, 0),
    SITE(28, 4, 85, 5, 70, 4, 13, 0),
    // Route 12
    SITE(30, 18, -5, 4, 62, 3, 13, 0),
    SITE(30, 3, -4, 5, 56, 3, 15, 0),
    SITE(30, 8, -4, 5, 56, 3, 15, 0),
    SITE(30, 11, 86, 5, 47, 2, 14, 0),
    // Route 16
    SITE(34, 9, 5, 5, 47, 2, 14, 0),
    // Route 23
    SITE(41, 4, 5, 9, 94, 1, 8, 0),
    // Sevii Islands
    SITE(44, 49, 4, 5, 56, 3, 0, 0),
    // Sevii Islands
    SITE(47, 11, 16, 5, 56, 2, 14, 0),
    SITE(47, -5, 47, 5, 70, 4, 13, 0),
    SITE(47, 8, 49, 5, 56, 2, 14, 0),
    SITE(47, 13, 49, 5, 63, 3, 0, 0),
    // Sevii Islands
    SITE(54, 38, 8, 5, 56, 2, 14, 0),
    // Sevii Islands
    SITE(56, -3, 9, 5, 56, 2, 14, 0),
    SITE(56, 9, 21, 6, 72, 2, 0, 0),
    // Sevii Islands
    SITE(60, 4, 13, 5, 56, 2, 14, 0),
    SITE(60, 10, 19, 5, 56, 2, 14, 0),
    SITE(60, -6, 51, 4, 62, 3, 13, 0),
    SITE(60, -7, 57, 3, 56, 1, 0, 0),
    // Trainer Tower
    SITE(62, 55, 6, 7, 112, 1, 0, 0),
    SITE(62, 57, 7, 3, 128, 0, 8, 0),
    // Sevii Islands
    SITE(64, 13, 61, 5, 56, 2, 14, 0),
    // Tanoby Ruins
    SITE(65, 10, 6, 3, 61, 0, 12, 0),
    SITE(65, 87, 8, 3, 61, 0, 12, 0),
    SITE(65, 31, 9, 3, 61, 0, 12, 0),
    SITE(65, 102, 10, 3, 61, 0, 12, 0),
    SITE(65, 119, 10, 3, 61, 0, 12, 0),
    SITE(65, 43, 11, 3, 61, 0, 12, 0),
    SITE(65, 11, 15, 3, 61, 0, 12, 0),
    // Safari Zone
    // Connected strips. The Meadow buffer starts one bay into the
    // Five Island Center, so preserve the offset of the other four.
    SITE(38, -7, 4, 6, 79, 4, 6, 0),
    SITE(38, -7, 11, 4, 62, 3, 13, 0),
    SITE(56, -7, 6, 4, 70, 3, 13, 0),
    SITE(62, 58, 43, 5, 70, 4, 13, 0),
    // Complete front rows within the seven-tile south connection.
    SITE(40, 5, 53, 7, 80, 1, 8, 0),
    SITE(40, 17, 54, 6, 79, 4, 6, 0),
    SITE(55, 59, 26, 5, 56, 2, 14, 0),
    SITE(55, 64, 26, 5, 70, 4, 13, 0),
    SITE(143, 28, 25, 5, 56, 3, 0, 0),
    // Safari Zone
    SITE(144, 39, 14, 5, 56, 3, 0, 0),
    // Safari Zone
    SITE(145, 42, 8, 5, 56, 3, 0, 0),
    // Safari Zone
    SITE(146, 10, 7, 6, 79, 4, 6, 0),
    SITE(146, 18, 18, 5, 56, 3, 0, 0),
