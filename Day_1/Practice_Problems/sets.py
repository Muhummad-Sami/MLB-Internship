# - Find unique values from a list.

Numbers = {3, 5, 7, 2, 8, -1, 4, 10, 12, 3, 5}
unique_numbers = set(Numbers)
print("Unique Numbers are: ", unique_numbers)

# - Perform union and intersection operations.
Set1 = {1, 2, 3, 4, 5}
Set2 = {4, 5, 6, 7, 8}

union_set = Set1.union(Set2)
print("Union of Set1 and Set2: ", union_set)

intersection_set = Set1.intersection(Set2)
print("Intersection of Set1 and Set2: ", intersection_set) 