from HGI_d3 import feedback
from HGI_d3 import all_codes
from HGI_d3 import filter_candidates


def main():
  print("Test 1: Feedback on exact and almost")
  print(feedback("AAAB", "AABB"))   # expect (3, 0)
  print(feedback("ABAB", "AABB"))   # expect (2, 2)
  print(feedback("AAAA", "BBBB"))   # expect (0, 0)
  print(feedback("ABCD", "DCBA"))   # expect (0, 4)

  print("Test 2: print all_codes")
  print(all_codes(2, ['A', 'B']))   # expect (AA,AB, BA, BB)
  print(len(all_codes(7, ['A', 'B', 'C', 'D', 'E'])))
 

  suspects = ["AABB", "ABAB", "ABBA", "BAAB", "BABA", "BBAA"]

  after_first = filter_candidates(suspects, "ABAB", (2, 2))
  print(after_first)

  after_second = filter_candidates(after_first, "AABB", (2, 2))
  print(after_second)

if __name__ == "__main__":
  main()
