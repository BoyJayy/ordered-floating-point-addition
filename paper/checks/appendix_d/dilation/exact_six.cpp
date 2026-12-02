// Lower-bound certificate for the six p=7 marks. Except for the first
// operand at K>=4, translations are arbitrary real numbers at every step.
#include <algorithm>
#include <array>
#include <cstdlib>
#include <iostream>
#include <set>
#include <string>
#include <vector>

using Shape = std::array<int, 6>;

bool representable(int eighths) {
  eighths = std::abs(eighths);
  while (eighths >= 128) {
    if (eighths % 2)
      return false;
    eighths /= 2;
  }
  return true;
}

std::vector<int> rounding_table(int top, int max_spacing, bool strict) {
  // Include both exterior neighbours to decide the corridor fringes.
  std::vector<int> nodes{8 * 64 - 4};
  for (int x = 64; x <= top; ++x) {
    int spacing = 1;
    while (x >= 128 * spacing)
      spacing *= 2;
    if (x % spacing == 0)
      nodes.push_back(8 * x);
  }
  std::vector<int> rounded(8 * top, -1);
  for (int z = 8 * 64 - 2; z < 8 * top - 4 * max_spacing; ++z) {
    auto it = std::lower_bound(nodes.begin(), nodes.end(), z);
    int hi = *it, lo = *(it - 1);
    int down = z - lo, up = hi - z;
    if (strict && down == up)
      continue;
    bool even_lo = (lo / (hi - lo)) % 2 == 0;
    rounded[z] = (down < up || (down == up && even_lo) ? lo : hi) / 8;
  }
  return rounded;
}

int main(int argc, char **argv) {
  if (argc != 3 && argc != 4)
    return 2;
  int steps = std::atoi(argv[1]);
  int k = std::atoi(argv[2]);
  if (steps < 1 || steps > 12 || k < 3 || k > 6)
    return 2;
  int top = 64 << k;
  int max_spacing = 1 << (k - 1);
  bool strict = argc == 4 && std::string(argv[3]) == "strict";
  auto rounded = rounding_table(top, max_spacing, strict);
  Shape target{0, 8, 16, 24, 32, 40};
  std::set<Shape> current{{0, 4, 8, 12, 16, 20}};
  for (int i = 1; i <= steps; ++i) {
    std::set<Shape> next;
    for (const auto &shape : current) {
      // z is the pre-round left endpoint, in eighths. The other
      // pre-round values are obtained by adding integer offsets.
      int limit = 8 * top - 4 * max_spacing - 8 * shape.back();
      // To finish at 144 the last left preimage must be in [143,145].
      int begin = i == steps ? 8 * 143 : 8 * 64 - 2;
      if (i == steps)
        limit = std::min(limit, 8 * 145 + 1);
      for (int z = begin; z < limit; ++z) {
        if (k >= 4 && i == 1 && !representable(z - 8 * 72))
          continue;
        int anchor = rounded[z];
        if (anchor < 0 || (i == steps && anchor != 144))
          continue;
        Shape successor{};
        bool possible = true;
        for (int j = 1; j < 6; ++j) {
          successor[j] = rounded[z + 8 * shape[j]] - anchor;
          if (successor[j] <= successor[j - 1] ||
              std::abs(successor[j] - target[j]) > max_spacing * (steps - i)) {
            possible = false;
            break;
          }
        }
        if (possible)
          next.insert(successor);
      }
    }
    current.swap(next);
    std::cout << "layer " << i << " shapes " << current.size() << '\n';
  }
  std::cout << "reachable " << current.count(target) << '\n';
}
