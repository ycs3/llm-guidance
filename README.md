# When Does Search Help? Program Synthesis under Imperfect LLM Guidance

```
search.py - main code with best_of_n, best_first, mcts implementations


Generate datasets

Usage: python3 dataset.py [n_tasks] [budget] [n_decoys]

python dataset.py 300 20000 0
python dataset.py 300 20000 1
python dataset.py 300 20000 2
python dataset.py 300 20000 3


Evaluations (experiments run best_of_n, best_first, mcts at guidance 0.2, 0.5, 0.8)

Usage: python evaluate.py [dataset.json] [budget] [decoy_prob]

python3 evaluate.py dataset_k0.json 50000 0.9
python3 evaluate.py dataset_k1.json 50000 0.9
python3 evaluate.py dataset_k2.json 50000 0.9
python3 evaluate.py dataset_k3.json 50000 0.9

python3 evaluate.py dataset_k0.json 50000 0.99
python3 evaluate.py dataset_k1.json 50000 0.99
python3 evaluate.py dataset_k2.json 50000 0.99
python3 evaluate.py dataset_k3.json 50000 0.99
```
