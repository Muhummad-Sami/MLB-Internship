# Find the largest number in a list.

Numbers = [3, 5, 7, 2, 8, -1, 4, 10, 12]
Largest_number = max(Numbers)
print("Largest Number is: ", Largest_number)

#  Find the second largest number.

# 1st method
Numbers.sort(reverse=True)
Second_largest = Numbers[1]
print("Second Largest Number is: ", Second_largest)

# 2nd method
Unique_numbers = set(Numbers)
Sorted = sorted(Unique_numbers)
second_largest = Sorted[-2]
print("Second Largest Number is: ", second_largest)

# Remove duplicate values from a list

list_with_dup = [1, 2, 3, 4, 4, 5, 5, 6]
list_without_dup = list(set(list_with_dup))
print("List without duplicates: ", list_without_dup)

# Reverse a list without using built-in `reverse()`

list_to_reverse = [1,2,3,4,5]
reversed_list = list_to_reverse[::-1]
print("Reversed List: ", reversed_list)

# Find common elements between two lists.

list1 = [1, 2, 3, 4, 5]
list2 = [4, 5, 6, 7, 8]
common_elements = list(set(list1) & set(list2))
print("Common elements: ", common_elements)


