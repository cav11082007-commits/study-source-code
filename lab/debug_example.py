def calculate_average(scores):
    total = 0

    for score in scores:
        total += score

    average = total / len(scores)
    return average


student_scores = [8, 9, 7, 10]
result = calculate_average(student_scores)

print("Average score:", result)
