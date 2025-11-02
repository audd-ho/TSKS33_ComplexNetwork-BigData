#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TSKS33 Hands-on session 4, load data

Erik G. Larsson 2020
"""

import snap
from gen_data import genmod10star
from gen_data import genLiveJournal
import random
import datetime


S = 10000
'''
# -- load 10-star --
G, h = genmod10star()

print("10 Star Graph")

# Task 1:
N = G.GetNodes()
sum = 0
for node in G.Nodes():
    sum += node.GetDeg()
avg = sum/N
print("Task 1 Average:", avg)

# Task 2:
uniform_sums = [0 for j in range(5)]
for i in range(5):
    random.seed(datetime.datetime.now().time())
    sampling_list = random.choices(range(N), k=S)
    for sample_node_id in sampling_list:
        uniform_sums[i] += h[sample_node_id]
    uniform_sums[i] /= S
print(f"Uniform Sampling Results: {uniform_sums}")
"""
Result is quite stable and close to the true value.
"""
# Task 3:
#print(G.GetNI(0))
#print(G.GetNI(0).GetDeg())
#print(G.GetNI(0).GetNbrNId(0))
random_neighbour_sums = [0 for j in range(5)]
for i in range(5):
    random.seed(datetime.datetime.now().time())
    sampling_list = random.choices(range(N), k=S)
    for sample_node_id in sampling_list:
        random_node_NI = G.GetNI(sample_node_id)
        #random_node_NI_deg = random_node_NI.GetDeg()
        #random_node_NI.GetNbrNId()
        random_neighbour_sums[i] += h[random_node_NI.GetNbrNId(random.randint(0, random_node_NI.GetDeg()-1))]
    random_neighbour_sums[i] /= S
print(f"Random Neighbour Sampling Results: {random_neighbour_sums}")
"""
Value differs quite largely from the true value but is similar to the theoretical expected value given for debugging.
The reason for the differ from the true value is because this method of sampling will be bias to certain nodes with more edges, since it has more neighbours and will end up bring the chosen neighbour more often and the data result will skew towards its value and its especially prominent in this 10 star since for 9 of the nodes, their neighbour is the centre and thus heavily skewed to whatever the centre has for its edge, in this case 9.
The reason it can match the theoretical expected value would likely be because this issue is considered and brought into calculation so its more of (7/10)*9 + (2/10)*(11/2) + (1/10)*(11/9) = 7.522222 :))
for i in range(10):
    print(h[i])
The variability of the results is also low, quite consistent
"""

# Task 4:

def random_walk(G, h, node_NI):
    #print(node_NI.GetDeg())
    return G.GetNI(node_NI.GetNbrNId(random.randint(0, node_NI.GetDeg()-1)))

#print(random_walk(G, h, G.GetNI(0)))

random_walk_sums = [0 for j in range(5)]
for i in range(5):
    random.seed(datetime.datetime.now().time())
    start_node = G.GetNI(random.randint(0, N-1))
    cur_node = start_node
    for j in range(S): ## steady state
        cur_node = random_walk(G, h, cur_node)
    for j in range(S):
        cur_node = random_walk(G, h, cur_node)
        random_walk_sums[i] += h[cur_node.GetId()]
    random_walk_sums[i] /= S
print(f"Uniform Random Walk Results: {random_walk_sums}")
"""
The value differs quite a bit from the True Value and is similar to the theoretical expected value.
It makes sense since in this graph, almost every other step in the walk brings the walk back to the centre again and the result is skewed again, similar to the previous Task 3 situation.
The theoretical expected value would likely have taken this into account and thus the value obtained is closer to this theoreticl expected value.
"""

# Task 5:

def metropolis_hasting_walk(G, h, node_NI):
    #print(node_NI.GetDeg())
    possible_next_node_NI = G.GetNI(node_NI.GetNbrNId(random.randint(0, node_NI.GetDeg()-1)))
    if node_NI.GetDeg() >= possible_next_node_NI.GetDeg():
        return possible_next_node_NI
    ## <= or < ?? continuous so doesnt really matter here but...???
    if random.random() <= (node_NI.GetDeg()/possible_next_node_NI.GetDeg()):
        return possible_next_node_NI
    return node_NI

#print(random_walk(G, h, G.GetNI(0)))

metropolis_hasting_walk_sums = [0 for j in range(5)]
for i in range(5):
    random.seed(datetime.datetime.now().time())
    start_node = G.GetNI(random.randint(0, N-1))
    cur_node = start_node
    for j in range(S): ## steady state
        cur_node = metropolis_hasting_walk(G, h, cur_node)
    for j in range(S):
        cur_node = metropolis_hasting_walk(G, h, cur_node)
        metropolis_hasting_walk_sums[i] += h[cur_node.GetId()]
        #print(metropolis_hasting_walk_sums[i])
    metropolis_hasting_walk_sums[i] /= S
print(f"Metropolis-Hasting Walk Results: {metropolis_hasting_walk_sums}")

"""
It is closer to the true value, likely due to the metric used to determine whether to move or stay, is the same metric being measured here.
It is also close to the theoretical value, probably due to these all being considered.
The results are all quite consistent near the theoretical expected value.
"""

# Task 6:
"""
The numerical results shows greater values in Task 3 and 4, due to the bias and method of sampling as mentioned earlier.
The type of graphs presented is a consideration, like tis 10 star shape should be more uniformly sampled without walks.
Another consideration is the size of the graph, if the graph is huge, it would take considerable computational power to calculate the average so a good sampling could allow us to obtain a good estimate of the true value with much less computation.
If no backtracking is allowed, there is a possiblity of being stuck on a leaf node. This could result in a bias skewing to the leaf node's data. Additionally, it could completely cut off an entire part of the graph if a part of the graph is singly linked.
"""
'''

import numpy as np 
import scipy

G, h = genmod10star()
## Theoretical values

def getNbrIdList(node_iterator):
    return [node_iterator.GetNbrNId(i) for i in range(node_iterator.GetDeg())]

def get_theoretical_needs(G, h):
    valid_node_ids = []
    for node in G.Nodes():
        valid_node_ids.append(node.GetId())
    M = max(valid_node_ids)+1
    N = G.GetNodes()
    #A = scipy.sparse.csr_matrix((M, M))
    A = None
    """
    print(A.shape)
    print(A[0][1])
    for node in G.Nodes():
        cur_node_id = node.GetId()
        for neighbour_node_id in getNbrIdList(node):
            print(cur_node_id, neighbour_node_id)
            A[cur_node_id][neighbour_node_id] = 1
    """
    return valid_node_ids, M, N, A

# Random Neighbour of Random Node
def theoretical_expected_random_neighbour_random_node(valid_node_ids, M, N, A, G, h):
    expected_val = 0
    for chosen_neighbour_node_id in valid_node_ids:
        """
        chance_of_getting_chosen_neighbour_node = 0
        for from_random_initial_node in valid_node_ids:
            chance_of_getting_chosen_neighbour_node += A[from_random_initial_node][chosen_neighbour_node_id]/G.GetNI(from_random_initial_node).GetDeg()
        """
        chance_of_getting_chosen_neighbour_node = sum([1/G.GetNI(from_random_initial_node_id).GetDeg() for from_random_initial_node_id in getNbrIdList(G.GetNI(chosen_neighbour_node_id))])
        expected_val += chance_of_getting_chosen_neighbour_node*h[chosen_neighbour_node_id]
    return expected_val/N

# Random Walks
def FAILED_theoretical_expected_random_walk(valid_node_ids, M, N, A, G, h):
    expected_val = 0
    for walked_to_node in valid_node_ids:
        chance_of_being_walked_to = 0
        cur_node = G.GetNI(walked_to_node)
        for possible_walked_from_node_id in getNbrIdList(cur_node):
            chance_of_being_walked_to += 1/G.GetNI(possible_walked_from_node_id).GetDeg()
        expected_val += chance_of_being_walked_to * h[walked_to_node]
    return expected_val

def theoretical_expected_random_walk(valid_node_ids, M, N, A, G, h):
    total_edges_in_graph = sum(G.GetNI(node_id).GetDeg() for node_id in valid_node_ids)
    expected_val = 0
    for node_id in valid_node_ids:
        expected_val += (G.GetNI(node_id).GetDeg()/total_edges_in_graph) * h[node_id]
    return expected_val

def theoretical_expected_metropolis_hastings_walk(valid_node_ids, M, N, A, G, h):
    expected_val = 0
    for node_id in valid_node_ids:
        expected_val += 1/N * h[node_id] ## vn = 1/N since using Metropolis-Hastings walk, based on the book "where 𝑣𝑛 are the stationary probabilities of the random walk (see Section 7.1.4). The only exception is when Metropolis-Hastings random walk is used, in which case 𝑣𝑛 = 1//𝑁 and the estimate is unbiased: E n ch𝑥i[naive] o = h𝑥i."
    return expected_val
"""
valid_node_ids, M, N, A = get_theoretical_needs(G,h)

print("theoretical_expected_random_neighbour_random_node:", theoretical_expected_random_neighbour_random_node(valid_node_ids, M, N, A, G, h))
print("theoretical_expected_random_walk:", theoretical_expected_random_walk(valid_node_ids, M, N, A, G, h))
print("theoretical_expected_metropolis_hastings_walk:", theoretical_expected_metropolis_hastings_walk(valid_node_ids, M, N, A, G, h))
"""
# -- load LiveJournal --
G, h = genLiveJournal()

print("Live Journal Graph")
'''
someL = []
for node in G.Nodes():
    someL.append(node.GetId())

print('max:', max(someL))
print('N:', G.GetNodes())
'''


## Theoretical values

valid_node_ids, M, N, A = get_theoretical_needs(G,h)

print("theoretical_expected_random_neighbour_random_node:", theoretical_expected_random_neighbour_random_node(valid_node_ids, M, N, A, G, h))
print("theoretical_expected_random_walk:", theoretical_expected_random_walk(valid_node_ids, M, N, A, G, h))
print("theoretical_expected_metropolis_hastings_walk:", theoretical_expected_metropolis_hastings_walk(valid_node_ids, M, N, A, G, h))

# Task 1:
N = G.GetNodes()
sum = 0
for node in G.Nodes():
    sum += h[node.GetId()]#node.GetDeg()
avg = sum/N
print("Task 1 Average:", avg)

# Task 2:
uniform_sums = [0 for j in range(5)]
for i in range(5):
    random.seed(datetime.datetime.now().time())
    sampling_list = [G.GetRndNId() for i in range(S)] 
    for sample_node_id in sampling_list:
        uniform_sums[i] += h[sample_node_id]
    uniform_sums[i] /= S
print(f"Uniform Sampling Results: {uniform_sums}")


# Task 3:
#print(G.GetNI(0))
#print(G.GetNI(0).GetDeg())
#print(G.GetNI(0).GetNbrNId(0))
random_neighbour_sums = [0 for j in range(5)]
for i in range(5):
    random.seed(datetime.datetime.now().time())
    sampling_list = [G.GetRndNId() for i in range(S)] 
    for sample_node_id in sampling_list:
        random_node_NI = G.GetNI(sample_node_id)
        #random_node_NI_deg = random_node_NI.GetDeg()
        #random_node_NI.GetNbrNId()
        random_neighbour_sums[i] += h[random_node_NI.GetNbrNId(random.randint(0, random_node_NI.GetDeg()-1))]
    random_neighbour_sums[i] /= S
print(f"Random Neighbour Sampling Results: {random_neighbour_sums}")

# Task 4:

def random_walk(G, h, node_NI):
    #print(node_NI.GetDeg())
    return G.GetNI(node_NI.GetNbrNId(random.randint(0, node_NI.GetDeg()-1)))

#print(random_walk(G, h, G.GetNI(0)))

random_walk_sums = [0 for j in range(5)]
for i in range(5):
    random.seed(datetime.datetime.now().time())
    start_node = G.GetNI(G.GetRndNId())
    cur_node = start_node
    for j in range(S): ## steady state
        cur_node = random_walk(G, h, cur_node)
    for j in range(S):
        cur_node = random_walk(G, h, cur_node)
        random_walk_sums[i] += h[cur_node.GetId()]
    random_walk_sums[i] /= S
print(f"Uniform Random Walk Results: {random_walk_sums}")

# Task 5:

def metropolis_hasting_walk(G, h, node_NI):
    #print(node_NI.GetDeg())
    possible_next_node_NI = G.GetNI(node_NI.GetNbrNId(random.randint(0, node_NI.GetDeg()-1)))
    if node_NI.GetDeg() >= possible_next_node_NI.GetDeg():
        return possible_next_node_NI
    ## <= or < ?? continuous so doesnt really matter here but...???
    if random.random() <= (node_NI.GetDeg()/possible_next_node_NI.GetDeg()):
        return possible_next_node_NI
    return node_NI

#print(random_walk(G, h, G.GetNI(0)))

metropolis_hasting_walk_sums = [0 for j in range(5)]
for i in range(5):
    random.seed(datetime.datetime.now().time())
    start_node = G.GetNI(random.randint(0, N-1))
    cur_node = start_node
    for j in range(S): ## steady state
        cur_node = metropolis_hasting_walk(G, h, cur_node)
    for j in range(S):
        cur_node = metropolis_hasting_walk(G, h, cur_node)
        metropolis_hasting_walk_sums[i] += h[cur_node.GetId()]
        #print(metropolis_hasting_walk_sums[i])
    metropolis_hasting_walk_sums[i] /= S
print(f"Metropolis-Hasting Walk Results: {metropolis_hasting_walk_sums}")


# Task 6:







#Extra! oh yeaaaa for random walk and the failed walk stuff
'''
what is the stationary probabilty vn used in calculating the theoretical expected value of a random walk for a graph
ChatGPT said:
ChatGPT

In the context of a random walk on a graph, the stationary probability vnvn​ (often denoted as πnπn​ in some texts) is the long-term probability that the random walk is found at node nn, after a large number of steps. In other words, it represents the equilibrium distribution over the nodes of the graph, where the probability of being at each node no longer changes over time.

For a random walk on a graph, the stationary distribution can be derived under certain assumptions (such as the graph being connected and ergodic), and it is typically related to the degree of each node in the graph.
Understanding Stationary Probability:

For a random walk on an undirected graph, the stationary probability vnvn​ (or πnπn​) for a node nn is given by:
vn=deg(n)∑m=1Mdeg(m)
vn​=∑m=1M​deg(m)deg(n)​

Where:

    vnvn​ (or πnπn​) is the stationary probability for node nn,
    deg(n)deg(n) is the degree of node nn, i.e., the number of edges connected to node nn,
    MM is the total number of nodes in the graph,
    The denominator ∑m=1Mdeg(m)∑m=1M​deg(m) is the sum of the degrees of all nodes in the graph, which represents the total number of edges in the graph.

Explanation:

    Stationary Distribution:
        The stationary probability vnvn​ gives the long-term fraction of time the random walk will spend at node nn, assuming the random walk has reached equilibrium. This is essentially the probability of being at node nn if the random walk is allowed to continue indefinitely.

    Dependence on Node Degree:
        The stationary probability depends on the degree of the node because, in a random walk, nodes with higher degrees are more "accessible" (i.e., there are more possible transitions to these nodes). Thus, a node with a higher degree will have a higher stationary probability.

    Normalization:
        The sum of the stationary probabilities across all nodes must equal 1, which ensures that the total probability across all nodes is normalized. This is why the denominator sums the degrees of all nodes.

Intuition:

    In a random walk, at each step, the walk moves from the current node to a randomly selected neighbor. Nodes with higher degrees have more neighbors to which the walk can move, making them "more likely" to be visited in the long run.

    As a result, the stationary probability is proportional to the node degree because a node's degree determines how likely it is to be visited during the random walk.

Example:

Consider a simple graph with 4 nodes (labeled 1, 2, 3, and 4), with the following connections (edges):

    Node 1 is connected to nodes 2 and 3.
    Node 2 is connected to nodes 1, 3, and 4.
    Node 3 is connected to nodes 1, 2, and 4.
    Node 4 is connected to nodes 2 and 3.

The degrees of the nodes are:

    deg(1)=2deg(1)=2
    deg(2)=3deg(2)=3
    deg(3)=3deg(3)=3
    deg(4)=2deg(4)=2

Now, we calculate the stationary probability for each node:

    Sum of degrees:
    ∑m=14deg(m)=2+3+3+2=10
    m=1∑4​deg(m)=2+3+3+2=10

    Stationary probabilities:
    v1=deg(1)∑m=14deg(m)=210=0.2
    v1​=∑m=14​deg(m)deg(1)​=102​=0.2
    v2=deg(2)∑m=14deg(m)=310=0.3
    v2​=∑m=14​deg(m)deg(2)​=103​=0.3
    v3=deg(3)∑m=14deg(m)=310=0.3
    v3​=∑m=14​deg(m)deg(3)​=103​=0.3
    v4=deg(4)∑m=14deg(m)=210=0.2
    v4​=∑m=14​deg(m)deg(4)​=102​=0.2

Thus, the stationary probabilities for each node are:

    v1=0.2v1​=0.2
    v2=0.3v2​=0.3
    v3=0.3v3​=0.3
    v4=0.2v4​=0.2

This means that, in the long run, the random walk will spend 20% of its time at nodes 1 and 4, and 30% of its time at nodes 2 and 3, which reflects the higher connectivity of nodes 2 and 3.
Conclusion:

The stationary probability vnvn​ for a node nn in a random walk on a graph is proportional to the degree of that node. It gives the probability of finding the random walk at that node after a large number of steps. The stationary distribution is important for calculating long-term behaviors in random walks, such as computing the theoretical expected value of a random walk or the likelihood of reaching certain nodes.
You said:
i tried '# Random Walks
def FAILED_theoretical_expected_random_walk(valid_node_ids, M, N, A, G, h):
    expected_val = 0
    for walked_to_node in valid_node_ids:
        chance_of_being_walked_to = 0
        cur_node = G.GetNI(walked_to_node)
        for possible_walked_from_node_id in getNbrIdList(cur_node):
            chance_of_being_walked_to += 1/G.GetNI(possible_walked_from_node_id).GetDeg()
        expected_val += chance_of_being_walked_to * h[walked_to_node]
    return expected_val' and it failed, i was using the same idea of essentially the chance of getting the node in long term from any other node, what is the issue here
ChatGPT said:
ChatGPT

It looks like you're trying to implement a function to compute the theoretical expected value of a random walk for a graph, where hh is the function or value associated with each node. Based on your description and the code, you're attempting to calculate the expected value by summing the probabilities of reaching each node in the long-term random walk and then weighting it by the value at that node.

There are a few issues in the code that might be causing it to fail:
1. Incorrect Probability Calculation for the Random Walk:

The core issue is in how you're calculating the probability of being walked to each node. You're summing the inverse of the degrees of the neighboring nodes (1 / G.GetNI(possible_walked_from_node_id).GetDeg()), but this is not quite correct for computing the stationary probability. For a random walk, the probability of being at a node nn in the long run is proportional to its degree, and you should use normalized degree values instead of just the inverse of the degrees of the neighbors.

The correct stationary probability vnvn​ for node nn (in an undirected graph) is given by:
vn=deg(n)∑m=1Mdeg(m)
vn​=∑m=1M​deg(m)deg(n)​

where deg(n)deg(n) is the degree of node nn, and the denominator sums over the degrees of all nodes in the graph. This gives the long-term probability of being at each node, and it's the value you should use to weight the corresponding node value h[n]h[n].
2. Fixing the Probability Calculation:

Instead of summing 1 / G.GetNI(possible_walked_from_node_id).GetDeg(), you should compute the stationary probability for each node by normalizing the degree. The overall stationary probability for node nn should be calculated as the degree of node nn divided by the sum of degrees of all nodes.
3. Correcting the Expected Value Calculation:

The theoretical expected value E[x]E[x] is the sum of the values at each node weighted by the stationary probability of being at that node. So for each node, you compute its stationary probability and then multiply it by the value h[n]h[n].
Here's the corrected code based on the above reasoning:

def theoretical_expected_random_walk(valid_node_ids, M, N, A, G, h):
    expected_val = 0
    total_degree = sum([G.GetNI(node).GetDeg() for node in valid_node_ids])  # sum of degrees of active nodes
    
    for walked_to_node in valid_node_ids:
        # Get the degree of the current node
        degree_of_walked_to_node = G.GetNI(walked_to_node).GetDeg()
        
        # Calculate the stationary probability (degree of node / total degree)
        stationary_prob = degree_of_walked_to_node / total_degree
        
        # Add the contribution of this node's value (h[walked_to_node]) weighted by its stationary probability
        expected_val += stationary_prob * h[walked_to_node]
    
    return expected_val

Explanation of Changes:

    Stationary Probability Calculation: Instead of using the inverse of the degrees of the neighboring nodes, we directly compute the stationary probability for each node, which is the degree of the node divided by the total degree of all active nodes. This gives the probability of being at node nn in the long term for a random walk.

    Total Degree: We first compute the sum of the degrees of all active nodes (valid_node_ids) to normalize the probabilities.

    Weighted Sum: For each node in valid_node_ids, we multiply its stationary probability by the value h[\text{walked_to_node}], and accumulate this into the expected value.

Example:

Let’s assume a simple graph where the active nodes have the following degrees and values:

    Node 0: degree = 3, h[0]=5h[0]=5
    Node 1: degree = 1, h[1]=2h[1]=2
    Node 2: degree = 2, h[2]=3h[2]=3

Let’s also assume that the total degree of all active nodes is the sum of the degrees of these nodes, which is 3+1+2=63+1+2=6.

For each node nn, we calculate the stationary probability:

    v0=36=0.5v0​=63​=0.5
    v1=16≈0.1667v1​=61​≈0.1667
    v2=26≈0.3333v2​=62​≈0.3333

Now, we compute the expected value:
E[x]=v0⋅h[0]+v1⋅h[1]+v2⋅h[2]
E[x]=v0​⋅h[0]+v1​⋅h[1]+v2​⋅h[2]
E[x]=0.5⋅5+0.1667⋅2+0.3333⋅3
E[x]=0.5⋅5+0.1667⋅2+0.3333⋅3
E[x]=2.5+0.3333+1.0=3.8333
E[x]=2.5+0.3333+1.0=3.8333

So, the theoretical expected value is approximately 3.83.
Conclusion:

The issue with your original code was the way you calculated the probabilities of being at a node in the long run. By using the stationary probability based on the degree of the nodes, we correctly weight each node's value to compute the expected value for the random walk.
You said:
is there a reason why we dont only consider the neighbours? since we travel from the neighbours
ChatGPT said:
ChatGPT

Yes, there's an important reason why we don't only consider the neighbors of each node when calculating the stationary probability in a random walk: the stationary probability reflects the long-term distribution of where the random walk is likely to be, which includes the structure of the graph beyond just immediate neighbors.

Let me explain why:
1. Stationary Distribution and Global View:

The stationary distribution (or stationary probability) represents the long-term probability of being at each node in the graph after many steps, regardless of where you start. It is not just determined by how many neighbors a node has (i.e., local structure), but rather by how the entire network is structured. It reflects the balance of the transitions between all nodes in the graph over time.

When you're calculating the stationary probability, you're essentially asking: "What is the long-term fraction of time the random walk will spend at each node, given the structure of the entire graph?" This requires considering not only a node's immediate neighbors, but also how the node connects to the rest of the graph. Even if a node is not directly connected to a particular node, its stationary probability is influenced by how reachable it is from other nodes, and this is captured through the degree of each node.
2. Why Not Just Consider Neighbors?

While it is true that the random walk travels from a node to its neighbors, the stationary probability of being at a node takes into account the entire graph structure, which includes the degree of each node. The degree (the number of edges connected to the node) influences how "accessible" the node is relative to others in the graph.

Specifically:

    The random walk can move to neighboring nodes, but each node's stationary probability is determined by how likely it is to be visited in the long run. This is proportional to its degree because higher-degree nodes are more likely to be visited (they have more paths leading into them).
    If you only considered the immediate neighbors, you would miss the larger global structure of the graph, which is critical to understanding the overall behavior of the random walk. For instance, if a node has a high degree but its neighbors have low degrees, the node will still have a relatively high stationary probability because it’s well-connected to the graph.

The key idea is that every node's stationary probability depends on the degrees of all nodes (not just its neighbors), and this reflects the overall connectivity and the likelihood of visiting nodes farther away.
3. Random Walks and Transitions:

A random walk's behavior depends on transitions between nodes. When you're at a node, you move to a randomly chosen neighboring node. But over time, the transitions between nodes (even distant nodes) influence how often you visit certain nodes. The stationary probability reflects the long-term trend of these transitions across the entire graph, which inherently involves considering the entire structure, not just local neighborhoods.

For example, if a node is highly connected (high degree), it will be more frequently visited in the long run, even if it’s not directly connected to the node you started from. Similarly, if a node has few connections but is "bridged" through other nodes, it may still have a significant stationary probability if those bridging nodes are highly connected.
4. Markov Chain Interpretation:

The random walk is a Markov Chain, and the stationary distribution is the distribution of the Markov chain in equilibrium. The stationary probability for node nn, vnvn​, satisfies the balance equations:
vn=∑mvm⋅P(m→n)
vn​=m∑​vm​⋅P(m→n)

Where P(m→n)P(m→n) is the transition probability from node mm to node nn. In the case of a simple random walk on an undirected graph, the transition probability is proportional to the degree of the neighboring nodes. The stationary probability vnvn​ depends on how the transitions balance over the entire network, not just immediate neighbors.
In summary:

    Global Structure Matters: The stationary probability is a global property of the graph that reflects the long-term behavior of the random walk, considering the entire graph structure and the degree distribution of all nodes.
    Neighbors are Part of the Story: While the walk happens between neighbors, the stationary probability reflects how likely you are to be at each node in the long term, which depends on the degree of the node and the entire graph, not just the immediate neighbors.
    Not Just Local: You must consider the whole graph because even distant nodes influence the random walk's steady-state behavior.

This is why the stationary probability involves the degree of each node relative to the sum of the degrees of all nodes, and not just the neighbors. It captures the overall connectivity of the graph, not just the immediate edges.
You said:
the best counter example for my code is with 2 nodes with 1 edge i guess? since chance_of_being_walked_to in my code would be 1 for each, and they would total to 2 in the overall of each but probility would exceed 1
ChatGPT said:
ChatGPT

Yes, you're absolutely right—using a simple graph with two nodes and one edge is a good counterexample to highlight the issue in your code. Let's break this down and understand why the probability calculation in your code would exceed 1 in this case.
1. The Graph:

Consider a graph with two nodes N0N0​ and N1N1​ connected by a single edge:

    Node 0Node 0 is connected to Node 1Node 1,
    Node 1Node 1 is connected to Node 0Node 0.

So, the adjacency matrix AA looks something like this (assuming undirected graph):
A=(0110)
A=(01​10​)

Both nodes have a degree of 1, i.e., deg(N0)=1deg(N0​)=1 and deg(N1)=1deg(N1​)=1.
2. Your Code’s Probability Calculation:

In your code, the chance_of_being_walked_to is calculated by summing up the inverse of the degrees of the neighboring nodes for a given node:

for possible_walked_from_node_id in getNbrIdList(cur_node):
    chance_of_being_walked_to += 1 / G.GetNI(possible_walked_from_node_id).GetDeg()

For each node N0N0​ and N1N1​:

    For N0N0​, the only neighbor is N1N1​, so chance_of_being_walked_tochance_of_being_walked_to would be:
    chance_of_being_walked_to=1/deg(N1)=1/1=1
    chance_of_being_walked_to=1/deg(N1​)=1/1=1
    Similarly, for N1N1​, the only neighbor is N0N0​, so:
    chance_of_being_walked_to=1/deg(N0)=1/1=1
    chance_of_being_walked_to=1/deg(N0​)=1/1=1

Thus, chance_of_being_walked_to is 1 for both nodes, and when you sum them up, the total probability for the two nodes will be:
1+1=2
1+1=2
3. Why This is Incorrect:

The key issue here is that probabilities cannot exceed 1. In the long run, the sum of the probabilities for all nodes must be 1 because they represent the distribution of the random walk across the nodes. However, in your code, the probability sum exceeds 1.

This happens because you're summing the inverse degrees of the neighboring nodes, which is not how stationary probabilities should be calculated. Instead, the stationary probability for a node should be proportional to its degree (not the inverse of the neighbor's degree) and normalized by the total degree of all nodes in the graph.
4. Correct Approach:

To fix this, we need to calculate the stationary probability by considering the degree of each node and then normalizing over the total degree. For the simple graph with two nodes, the stationary probabilities should be:

    The stationary probability for N0N0​ should be proportional to its degree deg(N0)deg(N0​), and similarly for N1N1​.
    In this case, both nodes have degree 1, so their stationary probabilities are:
    v0=deg(N0)deg(N0)+deg(N1)=11+1=12
    v0​=deg(N0​)+deg(N1​)deg(N0​)​=1+11​=21​
    v1=deg(N1)deg(N0)+deg(N1)=11+1=12
    v1​=deg(N0​)+deg(N1​)deg(N1​)​=1+11​=21​

Now the probabilities sum to:
12+12=1
21​+21​=1

Thus, the total probability is 1, which is correct.
5. Summary of Key Issues:

    Your original code uses the inverse degrees of the neighbors of a node, which does not lead to the correct stationary probabilities.
    For the stationary probability, you need to normalize the degrees of the nodes, taking into account the total degree of the graph (or the sum of the degrees of all nodes).
    In the counterexample of two nodes with one edge, the probabilities you compute in your code would sum to 2, which is incorrect. The correct stationary probability for each node should be 0.5 (since both nodes have degree 1 and the total degree is 2).

By adjusting your calculation to use the normalized degree (as shown earlier), the probabilities will sum correctly to 1, ensuring that your expected value calculation is valid.
'''