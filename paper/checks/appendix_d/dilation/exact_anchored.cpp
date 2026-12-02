// A second, anchored enumeration. Fixed p=7, 3<=K<=6; all transitions use
// dyadic operands representable with seven significant bits, or zero.
#include <algorithm>
#include <array>
#include <bitset>
#include <cstdlib>
#include <iostream>
#include <map>
#include <string>
#include <vector>
using Shape = std::array<int, 6>;
using Anchors = std::bitset<4096>;
using Layer = std::map<Shape, Anchors>;
int rounded(int z, bool strict) {
  int tick_spacing = 8;
  if (z < 512)
    tick_spacing = 4;
  else
    while (z >= 128 * tick_spacing)
      tick_spacing *= 2;
  int q = z / tick_spacing, r = z % tick_spacing;
  if (strict && 2 * r == tick_spacing)
    return -8;
  return tick_spacing *
         (q + (2 * r > tick_spacing || (2 * r == tick_spacing && q % 2)));
}
bool allowed(int a) {
  a = std::abs(a);
  while (a > 127) {
    if (a % 2)
      return false;
    a /= 2;
  }
  return true;
}
int main(int argc, char **argv) {
  int K = argc > 1 ? std::atoi(argv[1]) : 3,
      depth = argc > 2 ? std::atoi(argv[2]) : 8;
  if ((K < 3 || K > 6) || depth < 1 || depth > 12)
    return 2;
  bool strict = argc > 4 && std::string(argv[4]) == "strict";
  int top = 64 * (1 << K), H = 1 << (K - 1);
  std::vector<int> val(8 * top);
  std::vector<Anchors> allowed_src(8 * top);
  for (int z = 510; z < 8 * top - 4 * H; z++) {
    val[z] = rounded(z, strict) / 8;
    for (int x = 64; x < top; x++)
      if (allowed(z - 8 * x))
        allowed_src[z].set(x);
  }
  int initial_anchor = argc > 3 ? std::atoi(argv[3]) : 72;
  if (initial_anchor < 64 || initial_anchor + 20 >= top || initial_anchor % 4)
    return 2;
  Shape start = {0, 4, 8, 12, 16, 20}, target = {0, 8, 16, 24, 32, 40};
  int target_anchor = 144;
  if (argc > 4 && std::string(argv[4]) == "bridge") {
    target_anchor = 222;
    target.back() = 42;
  }
  std::vector<Layer> layer(depth + 1);
  layer[0][start].set(initial_anchor);
  for (int i = 1; i <= depth; i++) {
    for (auto const &it : layer[i - 1]) {
      auto const &s = it.first;
      auto const &anchors = it.second;
      int hcap = 1;
      while (4 * hcap <= s.back())
        hcap *= 2;
      int max_z = std::min(8 * top - 4 * H, 1024 * hcap);
      for (int z = 510; z + 8 * s.back() < max_z; z++) {
        int base = val[z];
        if (base < 0 || (i == depth && base != target_anchor))
          continue;
        Shape n = {};
        bool ok = true;
        for (int j = 5; j >= 1; j--) {
          n[j] = val[z + 8 * s[j]] - base;
          if ((j < 5 && n[j] >= n[j + 1]) || n[j] < j ||
              std::abs(n[j] - target[j]) > H * (depth - i)) {
            ok = false;
            break;
          }
        }
        if (!ok || !(allowed_src[z] & anchors).any())
          continue;
        layer[i][n].set(base);
      }
    }
    size_t cnt = 0;
    for (auto const &entry : layer[i])
      cnt += entry.second.count();
    std::cout << "layer " << i << " shapes " << layer[i].size()
              << " anchored states " << cnt << '\n'
              << std::flush;
  }
  if (!layer[depth].count(target)) {
    std::cout << "reachable 0\n";
    return 0;
  }
  std::cout << "reachable 1\n";
  Shape end = target;
  int anchor = target_anchor;
  std::vector<int> word;
  for (int i = depth; i > 0; --i) {
    bool found = false;
    for (auto const &it : layer[i - 1]) {
      auto const &s = it.first;
      for (int z = 8 * anchor - 4 * H; z <= 8 * anchor + 4 * H; z++) {
        if (z < 510 || z + 8 * s.back() >= 8 * top - 4 * H || val[z] != anchor)
          continue;
        bool ok = true;
        for (int j = 1; j < 6; j++)
          if (val[z + 8 * s[j]] != anchor + end[j]) {
            ok = false;
            break;
          }
        if (!ok)
          continue;
        for (int a = 64; a < top; a++)
          if (it.second[a] && allowed(z - 8 * a)) {
            word.push_back(z - 8 * a);
            anchor = a;
            found = true;
            break;
          }
        if (found)
          break;
      }
      if (found) {
        end = s;
        break;
      }
    }
    if (!found)
      return 3;
  }
  std::reverse(word.begin(), word.end());
  std::cout << "word, eighth-units:";
  for (int a : word)
    std::cout << ' ' << a;
  std::cout << '\n';
}
