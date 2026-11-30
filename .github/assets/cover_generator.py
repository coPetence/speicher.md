# Usage: python3 cover_generator.py banner.svg docs-cover.svg [--without-banner]
# Render the PNG afterwards with: rsvg-convert docs-cover.svg -o docs-cover.png
import math
import random
import re
import sys

banner_svg_path, output_svg_path = sys.argv[1], sys.argv[2]
include_banner = "--without-banner" not in sys.argv[3:]

COVER_WIDTH, COVER_HEIGHT = 1500, 800
TERRAIN_SEED = 119
GRID_STEP = 5
CONTOUR_INTERVAL = 40
HILL_COUNT = 8
SHORTEST_LINE_LENGTH = 80

BANNER_SCALE = 1.5
BANNER_TRANSLATE_X = 750 - 345 * BANNER_SCALE
BANNER_TRANSLATE_Y = 400 - 58 * BANNER_SCALE

randomizer = random.Random(TERRAIN_SEED)
hills = [
    (
        randomizer.uniform(-200, COVER_WIDTH + 200),
        randomizer.uniform(-200, COVER_HEIGHT + 200),
        randomizer.uniform(220, 420),
        randomizer.choice([-1, 1]) * randomizer.uniform(250, 520),
    )
    for _ in range(HILL_COUNT)
]


def terrain_height(x, y):
    height = 0.0
    for hill_x, hill_y, hill_radius, hill_height in hills:
        distance_squared = (x - hill_x) ** 2 + (y - hill_y) ** 2
        height += hill_height * math.exp(-distance_squared / (2 * hill_radius**2))
    return height


columns = COVER_WIDTH // GRID_STEP + 3
rows = COVER_HEIGHT // GRID_STEP + 3
heights = [[terrain_height((column - 1) * GRID_STEP, (row - 1) * GRID_STEP) for column in range(columns)] for row in range(rows)]


def grid_point(row, column):
    return ((column - 1) * GRID_STEP, (row - 1) * GRID_STEP)


def contour_segments(level):
    # Marching squares: every crossing point is keyed by the grid edge it lies on
    segments = []
    for row in range(rows - 1):
        for column in range(columns - 1):
            corners = [(row, column), (row, column + 1), (row + 1, column + 1), (row + 1, column)]
            crossings = []
            for index in range(4):
                start_corner, end_corner = corners[index], corners[(index + 1) % 4]
                start_is_below = heights[start_corner[0]][start_corner[1]] < level
                end_is_below = heights[end_corner[0]][end_corner[1]] < level
                if start_is_below != end_is_below:
                    crossings.append(tuple(sorted((start_corner, end_corner))))
            if len(crossings) == 2:
                segments.append((crossings[0], crossings[1]))
            elif len(crossings) == 4:
                segments.append((crossings[0], crossings[1]))
                segments.append((crossings[2], crossings[3]))
    return segments


def crossing_position(edge_key, level):
    (start_row, start_column), (end_row, end_column) = edge_key
    start_height = heights[start_row][start_column] - level
    end_height = heights[end_row][end_column] - level
    fraction = start_height / (start_height - end_height)
    start_x, start_y = grid_point(start_row, start_column)
    end_x, end_y = grid_point(end_row, end_column)
    return (start_x + fraction * (end_x - start_x), start_y + fraction * (end_y - start_y))


def chain_segments_into_lines(segments):
    neighbours_by_crossing = {}
    for first, second in segments:
        neighbours_by_crossing.setdefault(first, []).append(second)
        neighbours_by_crossing.setdefault(second, []).append(first)
    visited_segments = set()
    lines = []
    open_line_ends = [crossing for crossing, neighbours in neighbours_by_crossing.items() if len(neighbours) == 1]
    for start in open_line_ends + list(neighbours_by_crossing):
        for first_neighbour in neighbours_by_crossing[start]:
            if frozenset((start, first_neighbour)) in visited_segments:
                continue
            line = [start]
            current = first_neighbour
            visited_segments.add(frozenset((start, current)))
            while True:
                line.append(current)
                next_crossings = [
                    neighbour
                    for neighbour in neighbours_by_crossing[current]
                    if frozenset((current, neighbour)) not in visited_segments
                ]
                if not next_crossings:
                    break
                visited_segments.add(frozenset((current, next_crossings[0])))
                current = next_crossings[0]
            lines.append(line)
    return lines


def line_length(points):
    return sum(math.dist(points[index], points[index + 1]) for index in range(len(points) - 1))


lowest_height = min(min(row) for row in heights)
highest_height = max(max(row) for row in heights)
contour_paths = []
level = math.floor(lowest_height / CONTOUR_INTERVAL) * CONTOUR_INTERVAL + CONTOUR_INTERVAL / 2
while level < highest_height:
    for line in chain_segments_into_lines(contour_segments(level)):
        points = [crossing_position(crossing, level) for crossing in line]
        if line_length(points) >= SHORTEST_LINE_LENGTH:
            contour_paths.append("M" + " ".join(f"{x:.1f},{y:.1f}" for x, y in points[::2] + [points[-1]]))
    level += CONTOUR_INTERVAL


def sparkle_path(center_x, center_y, size):
    pinch = size * 0.18
    return (
        f"M{center_x} {center_y - size}"
        f"Q{center_x + pinch} {center_y - pinch} {center_x + size} {center_y}"
        f"Q{center_x + pinch} {center_y + pinch} {center_x} {center_y + size}"
        f"Q{center_x - pinch} {center_y + pinch} {center_x - size} {center_y}"
        f"Q{center_x - pinch} {center_y - pinch} {center_x} {center_y - size}Z"
    )


sparkles = [(170, 110, 20), (1330, 95, 13), (1395, 660, 24), (255, 700, 13), (1010, 720, 9), (575, 120, 9), (95, 470, 8), (1450, 330, 8)]
sparkle_paths = "".join(sparkle_path(*sparkle) for sparkle in sparkles)

banner_layers = ""
if include_banner:
    with open(banner_svg_path, encoding="utf-8") as banner_file:
        banner_path_data = dict(re.findall(r'<path class="([^"]+)" d="([^"]+)"', banner_file.read()))
    banner_transform = f"translate({BANNER_TRANSLATE_X} {BANNER_TRANSLATE_Y}) scale({BANNER_SCALE})"
    banner_layers = f"""  <g transform="{banner_transform}">
    <rect x="-14" y="-14" width="718" height="148" rx="30" fill="#000" filter="url(#soften)"/>
  </g>
  <g fill="#fff" shape-rendering="crispEdges" transform="{banner_transform}">
    <path d="{banner_path_data["shadow"]}"/>
    <path d="{banner_path_data["blocks"]}"/>
    <path stroke="#fff" stroke-width="2.5" stroke-linejoin="miter" d="{banner_path_data["tld"]}"/>
  </g>
"""

lines = "\n".join(f'    <path d="{path}"/>' for path in contour_paths)

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {COVER_WIDTH} {COVER_HEIGHT}" width="{COVER_WIDTH}" height="{COVER_HEIGHT}">
  <defs>
    <pattern id="hatching" width="28" height="16" patternUnits="userSpaceOnUse">
      <path d="M0 16L14 0L28 16" fill="none" stroke="#fff" stroke-opacity="0.07" stroke-width="1.5"/>
    </pattern>
    <filter id="soften" x="-20%" y="-60%" width="140%" height="220%">
      <feGaussianBlur stdDeviation="12"/>
    </filter>
  </defs>
  <rect width="{COVER_WIDTH}" height="{COVER_HEIGHT}" fill="#000"/>
  <rect width="{COVER_WIDTH}" height="{COVER_HEIGHT}" fill="url(#hatching)"/>
  <g fill="none" stroke="#fff" stroke-width="2.2" stroke-opacity="0.8" stroke-linejoin="round" stroke-linecap="round">
{lines}
  </g>
  <path fill="#fff" d="{sparkle_paths}"/>
{banner_layers}</svg>
"""

with open(output_svg_path, "w", encoding="utf-8") as output_file:
    output_file.write(svg)
