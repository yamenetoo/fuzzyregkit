# Employee data (not included)
Source: Akbari & Hesamian, DOI 10.1109/TFUZZ.2019.2900603, reused in SSRN 5678277.
Raw values not verified. Request original data from authors. Do not generate substitutes.
Use columns id, y_center,y_left,y_right, x1_center,x1_left,x1_right through x7,
and t. Use a meaningful scaled t, or a constant 0.5 for a cross-sectional model
with no separate nonparametric covariate. Declare bounds before fitting: JSON
low/high arrays of length 21, centre block then left then right spreads.
Run gnc-real --data employee.csv --bounds employee_bounds.json --out results/employee.
