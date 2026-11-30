# - Create a student record dictionary.

Studentrecord ={
    "Name" : "Sami Abid",
    "Age" : 20,
    "Gender" : "Male",
    "Grade" : "A",
    "Degree" : "BSCS"
}

print(Studentrecord)

# - Calculate average marks of students.

Marks = {
    "Math" : 85,
    "Science" : 90,
    "English" : 78,
    "History" : 88,
    "Art" : 92
}

total_marks = sum(Marks.values())
average_marks = total_marks / len(Marks)

print("Average Marks of Students: ", average_marks)

# - Count the frequency of words in a sentence.

Sentence = "This is a sample sentence. This sentence is for counting word frequency."
Words = Sentence.split()
frequency = {}
for word in Words:
    word = word.lower().strip(".")
    if word in frequency:
        frequency[word] += 1
    else:
        frequency[word] = 1

print("Word Frequency: ", frequency)