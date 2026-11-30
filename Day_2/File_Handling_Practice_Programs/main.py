# Create a text file and write data into it.

with open("sample.txt", "w") as file:
    file.write("Hello, this is a sample text file.\n")
    file.write("We are practicing file handling in Python.\n")
    file.write("This is the third line of the file.\n")

# - Read and display file contents.

with open("sample.txt", "r") as file:
    contents = file.read()
    print("File Contents:")
    print(contents)

# - Append new data to an existing file.
with open("sample.txt", "a") as file:
    file.write("This line is appended to the file.\n")

with open("sample.txt", "r") as file:
    contents = file.read()
    print("Updated File Contents:")
    print(contents)

# - Count the number of lines in a file.
with open("sample.txt", "r") as file:
    lines = file.readlines()
    line_count = len(lines)
    print(f"Number of lines in the file: {line_count}")
