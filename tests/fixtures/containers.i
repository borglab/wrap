#include <containers.h>

namespace containers {

// std::forward_list, which has neither size() nor find()
class Stack {
  Stack();
  @pybind_lambda
  void push_front(int number);

  __len__();
  __contains__(int number);
  __iter__();
};

// std::set
class Names {
  Names();
  @pybind_lambda
  void insert(string name);

  __len__();
  __contains__(string name);
  __iter__();
};

}
