# Count occurrences of an element.
Tuple = (1, 2, 3, 4, 5, 1, 2, 1)
count_of_1 = Tuple.count(1)
print("Count of 1 in Tuple: ", count_of_1)

# - Convert a tuple into a list and vice versa.

List = list(Tuple)
print("Tuple converted to List: ", List)
print(type(List))

Tuple_from_list = tuple(List)
print("List converted back to Tuple: ", Tuple_from_list)
print(type(Tuple_from_list))

