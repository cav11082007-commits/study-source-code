first_row = [1,2,3,4]
    first_col = [1,5,9,13]
    rows = len(first_col)
    cols = len(first_row)
    matrix = [[0]*cols for _ in range(cols)]
    for c in range(cols):
        matrix[0][c] = first_row[c]
    for r in range(rows):
        matrix[r][0] = first_col[r]

    # Fill the rest of the matrix 
    for r in range(1,rows):
        for c in range(1,cols):
            matrix[r][c] = matrix[r+1][c+1] + matrix[r][c-1] + matrix[r-1][c]