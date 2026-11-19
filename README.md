# llm-guidance
```
program:
['PUSH_X', 'PUSH_2', 'MUL', 'PUSH_1', 'ADD']
input:
[1, 3, 5, 7, 9]

[best of n]
guidance_prob: 0.1
best_of_n: 0 out of 100
None
guidance_prob: 0.2
best_of_n: 1 out of 100
(['PUSH_X', 'PUSH_1', 'MUL', 'PUSH_X', 'PUSH_-1', 'SUB', 'ADD'], [[3], [7], [11], [15], [19]])
guidance_prob: 0.3
best_of_n: 0 out of 100
None
guidance_prob: 0.4
best_of_n: 2 out of 100
(['PUSH_X', 'PUSH_2', 'MUL', 'PUSH_1', 'ADD'], [[3], [7], [11], [15], [19]])
guidance_prob: 0.5
best_of_n: 1 out of 100
(['PUSH_X', 'PUSH_2', 'MUL', 'PUSH_1', 'ADD'], [[3], [7], [11], [15], [19]])
guidance_prob: 0.6
best_of_n: 6 out of 100
(['PUSH_X', 'PUSH_2', 'MUL', 'PUSH_1', 'ADD'], [[3], [7], [11], [15], [19]])
guidance_prob: 0.7
best_of_n: 21 out of 100
(['PUSH_X', 'PUSH_2', 'MUL', 'PUSH_1', 'ADD'], [[3], [7], [11], [15], [19]])
guidance_prob: 0.8
best_of_n: 29 out of 100
(['PUSH_X', 'PUSH_2', 'MUL', 'PUSH_1', 'ADD'], [[3], [7], [11], [15], [19]])
guidance_prob: 0.9
best_of_n: 53 out of 100
(['PUSH_X', 'PUSH_2', 'MUL', 'PUSH_1', 'ADD'], [[3], [7], [11], [15], [19]])

[best first search]
guidance_prob: 0.1
best first search:
(['PUSH_1', 'PUSH_X', 'ADD', 'PUSH_X', 'ADD'], [[3], [7], [11], [15], [19]])
guidance_prob: 0.2
best first search:
(['PUSH_X', 'PUSH_2', 'MUL', 'PUSH_1', 'ADD'], [[3], [7], [11], [15], [19]])
guidance_prob: 0.3
best first search:
(['PUSH_X', 'PUSH_2', 'MUL', 'PUSH_1', 'ADD'], [[3], [7], [11], [15], [19]])
guidance_prob: 0.4
best first search:
(['PUSH_X', 'PUSH_2', 'MUL', 'PUSH_1', 'ADD'], [[3], [7], [11], [15], [19]])
guidance_prob: 0.5
best first search:
(['PUSH_X', 'PUSH_2', 'MUL', 'PUSH_1', 'ADD'], [[3], [7], [11], [15], [19]])
guidance_prob: 0.6
best first search:
(['PUSH_X', 'PUSH_2', 'MUL', 'PUSH_1', 'ADD'], [[3], [7], [11], [15], [19]])
guidance_prob: 0.7
best first search:
(['PUSH_X', 'PUSH_2', 'MUL', 'PUSH_1', 'ADD'], [[3], [7], [11], [15], [19]])
guidance_prob: 0.8
best first search:
(['PUSH_X', 'PUSH_2', 'MUL', 'PUSH_1', 'ADD'], [[3], [7], [11], [15], [19]])
guidance_prob: 0.9
best first search:
(['PUSH_X', 'PUSH_2', 'MUL', 'PUSH_1', 'ADD'], [[3], [7], [11], [15], [19]])
```
