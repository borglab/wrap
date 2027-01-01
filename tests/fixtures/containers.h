#pragma once

#include <algorithm>
#include <cctype>
#include <forward_list>
#include <set>
#include <string>

namespace containers {

using Stack = std::forward_list<int>;

struct IgnoreCase {
  bool operator()(const std::string& a, const std::string& b) const {
    return std::lexicographical_compare(
        a.begin(), a.end(), b.begin(), b.end(),
        [](char x, char y) { return std::tolower(x) < std::tolower(y); });
  }
};

using Names = std::set<std::string, IgnoreCase>;

}  // namespace containers
