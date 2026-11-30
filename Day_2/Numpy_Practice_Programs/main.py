# - Create 1D and 2D arrays.
import numpy as np

# Create a 1D array
arr1d = np.array([1, 2, 3, 4, 5])

# Create a 2D array
arr2d = np.array([[1, 2, 3], [4, 5, 6]])

#  - Perform arithmetic operations on arrays.
sum_1d = np.sum(arr1d)
sum_2d = np.sum(arr2d)
print("Sum of 1D array:", sum_1d)
print("Sum of 2D array:", sum_2d)

subtraction_1d = arr1d - 2
subtraction_2d = arr2d - 1
print("Subtraction of 1D array:", subtraction_1d)
print("Subtraction of 2D array:", subtraction_2d)

multiplication_1d = arr1d * 2
multiplication_2d = arr2d * 3
print("Multiplication of 1D array:", multiplication_1d)
print("Multiplication of 2D array:", multiplication_2d)

division_1d = arr1d / 2
division_2d = arr2d / 2 
print("Division of 1D array:", division_1d)
print("Division of 2D array:", division_2d)

#  - Find the maximum, minimum, mean, and sum of an array.
max_1d = np.max(arr1d)
min_1d = np.min(arr1d)
mean_1d = np.mean(arr1d)

max_2d = np.max(arr2d)
min_2d = np.min(arr2d)
mean_2d = np.mean(arr2d)

print("Maximum of 1D array:", max_1d)
print("Minimum of 1D array:", min_1d)
print("Mean of 1D array:", mean_1d)

print("Maximum of 2D array:", max_2d)
print("Minimum of 2D array:", min_2d)
print("Mean of 2D array:", mean_2d)

#  - Reshape arrays into different dimensions.
reshaped_1d = arr1d.reshape(5, 1)  # Reshape to 5 rows and 1 column
reshaped_2d = arr2d.reshape(3, 2)  # Reshape to 3 rows and 2 columns
print("Reshaped 1D array:\n", reshaped_1d)
print("Reshaped 2D array:\n", reshaped_2d)

# - Slice and index arrays.
print("First element of 1D array:", arr1d[0])
print("First row of 2D array:\n", arr2d[0])
print("Element at row 1, column 2 of 2D array:", arr2d[1, 2])

