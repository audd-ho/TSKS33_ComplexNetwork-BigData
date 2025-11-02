import numpy as np

# choose the sub-network
subnetwork_chosen = "1"

def extract_graph_data(subnetwork_chosen):
    link_data = np.genfromtxt(f"links/{subnetwork_chosen}.txt",delimiter=' ',dtype=int)
    title_file = open(f"titles/{subnetwork_chosen}.txt", "r")
    title_data = title_file.read().splitlines()
    return link_data, title_data

link_data, title_data = extract_graph_data(subnetwork_chosen)

#print(link_data)
#print(title_data)
num_nodes = len(title_data)
num_edges = len(link_data)

# Task 1:
nodes_i_o_degree = [[i, 0, 0] for i in range(1, num_nodes+1)]
## iterate through nodes and add accordingly, take note of indexing so need -1 to index correct node
for edge_out, edge_in in link_data:
    nodes_i_o_degree[edge_in-1][1] += 1
    nodes_i_o_degree[edge_out-1][2] += 1
    

#print(nodes_i_o_degree)
## top 5 highest in-degree and out-degree
def print_top_5_degree(nodes_i_o_data, title_data):
    top_5_in = sorted(nodes_i_o_data, key=lambda node_info: node_info[1], reverse=True)[:5]
    top_5_out = sorted(nodes_i_o_data, key=lambda node_info: node_info[2], reverse=True)[:5]
    print("Top 5 in-degree nodes: ", end="")
    for node_info in top_5_in:
        print(title_data[node_info[0]-1], f"{node_info[1]:.6f}", f"{node_info[2]:.6f}", end=", ")
    print()
    print("Top 5 out-degree nodes: ", end="")
    for node_info in top_5_out:
        print(title_data[node_info[0]-1], f"{node_info[1]:.6f}", f"{node_info[2]:.6f}", end=", ")
    print()

#print_top_5_degree(nodes_i_o_degree, title_data)

nodes_i_o_centrality = [[node_id, node_in_degree/num_edges, node_out_degree/num_edges] for node_id, node_in_degree, node_out_degree in nodes_i_o_degree]
print("Task 1 Centrality Scores:")
print_top_5_degree(nodes_i_o_centrality, title_data)

# Task 2:

def print_top_5_hub_authority(nodes_i_o_data, title_data):
    top_5_hub = sorted(nodes_i_o_data, key=lambda node_info: node_info[1], reverse=True)[:5]
    top_5_auth = sorted(nodes_i_o_data, key=lambda node_info: node_info[2], reverse=True)[:5]
    print("Top 5 hub nodes: ", end="")
    for node_info in top_5_hub:
        print(title_data[node_info[0]-1], f"{node_info[1]:.6f}", f"{node_info[2]:.6f}", end=", ")
    print()
    print("Top 5 authority nodes: ", end="")
    for node_info in top_5_auth:
        print(title_data[node_info[0]-1], f"{node_info[1]:.6f}", f"{node_info[2]:.6f}", end=", ")
    print()

#nodes_hub_authority = [[i, 1, 1] for i in range(1, num_nodes+1)]
'''
cur_hub_score = np.ones(num_nodes)
cur_auth_score = np.ones(num_nodes)
for i in range(50): ## no of iterations to update hub and authority
    ## 1 iteration goes through link_data
    new_hub_score = np.zeros(num_nodes)
    new_auth_score = np.zeros(num_nodes)
    for node_from, node_to in link_data:
        new_hub_score[node_from-1] += cur_auth_score[node_to-1]
        new_auth_score[node_to-1] += cur_hub_score[node_from-1]
    cur_hub_score = new_hub_score
    cur_auth_score = new_auth_score

hub_divider = 0
for hub_score in cur_hub_score:
    hub_divider += hub_score**2
hub_divider = np.sqrt(hub_divider)

auth_divider = 0
for auth_score in cur_auth_score:
    auth_divider += auth_score**2
auth_divider = np.sqrt(auth_divider)

norm_hub_score = np.array([hub_score/hub_divider for hub_score in cur_hub_score])
norm_auth_score = np.array([auth_score/auth_divider for auth_score in cur_auth_score])

## further_normalisation_to_sum_to_one
extra_norm_hub_score = norm_hub_score/sum(norm_hub_score)
extra_norm_auth_score = norm_auth_score/sum(norm_auth_score)


nodes_hub_authority = [[node_enum+1, norm_hub, norm_auth] for node_enum, (norm_hub, norm_auth) in (enumerate(zip(extra_norm_hub_score, extra_norm_auth_score)))]
'''


# Step 1: Create adjacency matrix
A = np.zeros((num_nodes, num_nodes))
for node_from, node_to in link_data:
    A[node_from - 1, node_to - 1] = 1  # Convert to 0-based indexing

# Step 2: Initialize hub and authority scores
hub = np.ones(num_nodes)
authority = np.ones(num_nodes)

# Step 3: Set parameters for iteration
max_iter = 100
tolerance = 1e-6

# Step 4: Iterate and update hub and authority scores
for i in range(max_iter):
    # Update hub and authority scores
    new_hub = np.dot(A, authority)  # hub = A * authority
    new_authority = np.dot(A.T, hub)  # authority = A.T * hub
    
    # Normalize scores ## to prevent the value from going too high and inflating, can cause integer overflow
    new_hub = new_hub / np.linalg.norm(new_hub, 2)  # L2 norm
    new_authority = new_authority / np.linalg.norm(new_authority, 2)  # L2 norm

    # Check for convergence (stop if the change is small)
    if np.linalg.norm(new_hub - hub, 2) < tolerance and np.linalg.norm(new_authority - authority, 2) < tolerance:
        break
    
    # Update current scores
    hub = new_hub
    authority = new_authority

# Step 5: Normalize final scores (to sum to 1)
hub = hub / np.sum(hub)
authority = authority / np.sum(authority)

# Step 6: Combine node index with its normalized hub and authority scores
nodes_hub_authority = [
    [node_enum + 1, norm_hub, norm_auth]
    for node_enum, (norm_hub, norm_auth) in enumerate(zip(hub, authority))
]

# Output the result (just for inspection)
#print(nodes_hub_authority)


print("Task 2 Hub and Centrality Centrality Scores:")
print_top_5_hub_authority(nodes_hub_authority, title_data)


# Task 3:
adjacency_matrix = np.zeros((num_nodes, num_nodes))
for node_from, node_to in link_data:
    adjacency_matrix[node_from - 1, node_to - 1] = 1  # Convert to 0-based indexing
    #adjacency_matrix[node_to - 1, node_from - 1] = 1  # notes version of Ann' where its (to, from)
## initial default centrality
c_0 = np.ones(num_nodes)

max_iter = 100
convergence_threshold = 1e-6

## c_i is centrality of ith iteration
cur_c_i = c_0 ## for the iteration to start
for i in range(max_iter):
    new_c_i = cur_c_i@adjacency_matrix
    #new_c_i = adjacency_matrix@cur_c_i # notes version of Ann' where its (to, from)
    if (np.linalg.norm(new_c_i-cur_c_i)) < convergence_threshold:
        cur_c_i = new_c_i
        break
    cur_c_i = new_c_i
convergence_c = cur_c_i
largest_eigenvalue = (convergence_c@adjacency_matrix)/np.where(convergence_c == 0, 1, convergence_c)
largest_eigenvalue = np.max(largest_eigenvalue)
#largest_eigenvalue = (adjacency_matrix@convergence_c)/convergence_c # notes version of Ann' where its (to, from)

norm_c = convergence_c/sum(convergence_c)
nodes_norm_c = [(node_id+1, node_norm_c) for (node_id, node_norm_c) in enumerate(norm_c)]
top_5_eigenvector_centrality = sorted(nodes_norm_c, key = lambda item: item[1], reverse=True)[:5]
print("largest_eigenvalue:", largest_eigenvalue)
print("Top 5 eigenvector centrality nodes: ", end="")
for node_info in top_5_eigenvector_centrality:
    print(title_data[node_info[0]-1], f"{node_info[1]:.6f}", end=", ")
print()


# Task 4:
notes_adjacency_matrix = np.zeros((num_nodes, num_nodes))
for node_from, node_to in link_data:
    notes_adjacency_matrix[node_to - 1, node_from - 1] = 1  # notes version of Ann' where its (to, from)
chosen_constant_a = 0.85/np.abs(largest_eigenvalue)

inv_N = (1/num_nodes)
inv_IN_aA = (np.linalg.inv(np.identity(num_nodes)-chosen_constant_a*notes_adjacency_matrix))
u = np.ones(num_nodes)
solution_vector_ck = inv_N*inv_IN_aA@u
norm_solution_vector_ck = solution_vector_ck/sum(solution_vector_ck)
nodes_norm_ck = [(node_id+1, node_norm_ck) for (node_id, node_norm_ck) in enumerate(norm_solution_vector_ck)]
top_5_eigenvector_centrality_k = sorted(nodes_norm_ck, key = lambda item: item[1], reverse=True)[:5]

print("chosen_constant_a:", chosen_constant_a)
print("Top 5 eigenvector centrality k (Katz Centrality) nodes: ", end="")
for node_info in top_5_eigenvector_centrality_k:
    print(title_data[node_info[0]-1], f"{node_info[1]:.6f}", end=", ")
print()

# Task 5:

H = notes_adjacency_matrix.copy()
for i, (_,_,k_out) in enumerate(nodes_i_o_degree):
    if k_out == 0:
        H[:, i] = inv_N
    else:
        H[:, i] /= k_out
'''
H = notes_adjacency_matrix / np.sum(notes_adjacency_matrix, axis=0)
H = np.where(np.isnan(H), 0, H)
'''
#print(H)

## closed form solution
pagerank_a = 0.85

def pagerank_output(pagerank_a):
    C_pagerank = ((1-pagerank_a)/num_nodes) * np.linalg.inv(np.identity(num_nodes)-pagerank_a*H)@u
    norm_C_pagerank = C_pagerank/sum(C_pagerank)
    nodes_norm_C_pagerank = [(node_id+1, node_norm_cPR) for (node_id, node_norm_cPR) in enumerate(norm_C_pagerank)]
    top_5_C_PR = sorted(nodes_norm_C_pagerank, key = lambda item: item[1], reverse=True)[:5]

    print("pagerank_a:", pagerank_a)
    print("Top 5 pagerank centrality nodes: ", end="")
    for node_info in top_5_C_PR:
        print(title_data[node_info[0]-1], f"{node_info[1]:.6f}", end=", ")
    print()
    return norm_C_pagerank
pagerank_output(0.3)
pagerank_output(0.99)
task5_out = pagerank_output(pagerank_a)

# Task 6:

def get_top3_nodes(pagerank_a):
    C_pagerank = ((1-pagerank_a)/num_nodes) * np.linalg.inv(np.identity(num_nodes)-pagerank_a*H)@u
    norm_C_pagerank = C_pagerank/sum(C_pagerank)
    nodes_norm_C_pagerank = [(node_id+1, node_norm_cPR) for (node_id, node_norm_cPR) in enumerate(norm_C_pagerank)]
    top_5_C_PR = sorted(nodes_norm_C_pagerank, key = lambda item: item[1], reverse=True)[:5]
    return top_5_C_PR[:3]

from matplotlib import pyplot as plt

def iterative_pagerank_output(pagerank_a, plot_prior=False):
    #print(H)
    ## u@np.transpose(u) cannot!!!
    G = pagerank_a*H + ((1-pagerank_a)/num_nodes)*np.ones((num_nodes, num_nodes))
    #print(G)
    if plot_prior:
        prior_top3 = get_top3_nodes(pagerank_a)
        plotting_dict = {(node_id-1): [] for node_id, _ in prior_top3}
        eclidean_norm_diff = []
    C_PR = np.full((num_nodes,), 1/num_nodes)
    ## want 100 iterations so no threshold set
    for i in range(1, 101):
        C_PR = G@C_PR
        C_PR = C_PR/sum(C_PR)
        if plot_prior:
            for node_id_zeroed in plotting_dict.keys():
                plotting_dict[node_id_zeroed].append(C_PR[node_id_zeroed])
            eclidean_norm_diff.append(np.linalg.norm(task5_out-C_PR))
        if i in [1,2,3,5,10,100]:
            print_cur_CPR(C_PR, i)
    if plot_prior:
        plt.plot(eclidean_norm_diff)
        plt.show()
        x = list(range(1, 101))
        plt.plot(x, [prior_top3[0][1] for i in range(100)], label=f"Task 5 {title_data[prior_top3[0][0]-1]}")
        plt.plot(x, [prior_top3[1][1] for i in range(100)], label=f"Task 5 {title_data[prior_top3[1][0]-1]}")
        plt.plot(x, [prior_top3[2][1] for i in range(100)], label=f"Task 5 {title_data[prior_top3[2][0]-1]}")
        for k,v in plotting_dict.items():
            plt.plot(x, v, label = title_data[k], linestyle="dashed")
        plt.legend(loc="best")
        plt.show()
    print_cur_CPR(C_PR, 100)

def print_cur_CPR(norm_iter_c_pr, iteration_count):
    nodes_iter_norm_C_pagerank = [(node_id+1, node_norm_cPR) for (node_id, node_norm_cPR) in enumerate(norm_iter_c_pr)]
    top_iter_5_C_PR = sorted(nodes_iter_norm_C_pagerank, key = lambda item: item[1], reverse=True)[:5]

    print("pagerank_a:", pagerank_a, "iteration:", iteration_count)
    print("Top 5 iterative pagerank centrality nodes: ", end="")
    for node_info in    top_iter_5_C_PR:
        print(title_data[node_info[0]-1], f"{node_info[1]:.6f}", end=", ")
    print()

iterative_pagerank_output(0.85, plot_prior=True)

# Task 7:
"""
With regards to sub-network 2
The results are plausible since years bring on top in terms of how often they are referenced is likely.
Almost every page will reference some year, due to its creation date, or release date, or these sort so years are likely and plausible.
"""

# Task 8:
"""
Top out degrees and top hubs are very similar, probably because the more degrees out you have, the more likely you are a greater hub and vice versa, they have some correlation based on the way they are calculated
Names being referenced or credited to for authority makes sense as well.
The other centralities all have similar ranking for their top 5 pages as well and it shows how commonly these pages are likely to be linked to other pages and being in the "centre of attention", always leading through them.
"""


"""
Task 1 Centrality Scores:
Top 5 in-degree nodes: United_States 0.008958 0.000301, 2007 0.006451 0.001657, 2008 0.006422 0.001620, 2006 0.004626 0.000154, 2005 0.004017 0.001539, 
Top 5 out-degree nodes: Black_Hebrew_Israelites 0.000051 0.002309, Colorado_Eastern_Plains 0.000154 0.002163, Business_Link 0.000015 0.002133, Andorra_la_Vella 0.000022 0.002126, Arizona_Stadium 0.000007 0.002089, 

Task 2 Hub and Centrality Centrality Scores:
Top 5 hub nodes: Arizona_Stadium 0.003459 0.000001, American_Civil_Rights_Movement_(1896-1954) 0.003432 0.000008, Delta_Southern_Railroad 0.003405 0.000191, 1988 0.003400 0.000896, Area 0.003385 0.000195, 
Top 5 authority nodes: North_America 0.000000 0.003495, New_York,_Susquehanna_and_Western_Railway 0.000001 0.003432, Utah_Railway 0.000109 0.003427, Bay_Line_Railroad 0.001157 0.003403, Amtrak 0.000044 0.003400, 

largest_eigenvalue: 49.0593199124881
Top 5 eigenvector centrality nodes: United_States 0.008890, 2007 0.006224, 2008 0.006219, 2006 0.004626, 2005 0.004162, 
chosen_constant_a: 0.017325963782543828

Top 5 eigenvector centrality k (Katz Centrality) nodes: United_States 0.007532, 2007 0.005309, 2008 0.005308, 2006 0.003935, 2005 0.003534, 
pagerank_a: 0.3
Top 5 pagerank centrality nodes: United_States 0.006107, 2007 0.004026, 2008 0.003969, Geographic_coordinate_system 0.002669, Wikimedia_Commons 0.002614, 
pagerank_a: 0.99
Top 5 pagerank centrality nodes: United_States 0.019914, 2007 0.013216, 2008 0.012360, Ritual 0.008694, 2006 0.008294, 
pagerank_a: 0.85
Top 5 pagerank centrality nodes: United_States 0.017003, 2007 0.011259, 2008 0.010662, Wikimedia_Commons 0.007094, Geographic_coordinate_system 0.007037, 
pagerank_a: 0.85 iteration: 1
Top 5 iterative pagerank centrality nodes: United_States 0.016632, 2008 0.010636, 2007 0.010633, Geographic_coordinate_system 0.006801, Wikimedia_Commons 0.006575, 
pagerank_a: 0.85 iteration: 2
Top 5 iterative pagerank centrality nodes: United_States 0.016765, 2007 0.010989, 2008 0.010552, Geographic_coordinate_system 0.007274, Wikimedia_Commons 0.007213, 
pagerank_a: 0.85 iteration: 3
Top 5 iterative pagerank centrality nodes: United_States 0.016819, 2007 0.011273, 2008 0.010835, Wikimedia_Commons 0.007190, Geographic_coordinate_system 0.007181, 
pagerank_a: 0.85 iteration: 5
Top 5 iterative pagerank centrality nodes: United_States 0.017059, 2007 0.011286, 2008 0.010662, Wikimedia_Commons 0.007109, Geographic_coordinate_system 0.007052, 
pagerank_a: 0.85 iteration: 10
Top 5 iterative pagerank centrality nodes: United_States 0.017003, 2007 0.011259, 2008 0.010662, Wikimedia_Commons 0.007094, Geographic_coordinate_system 0.007037, 
pagerank_a: 0.85 iteration: 100
Top 5 iterative pagerank centrality nodes: United_States 0.017003, 2007 0.011259, 2008 0.010662, Wikimedia_Commons 0.007094, Geographic_coordinate_system 0.007037, 
pagerank_a: 0.85 iteration: 100
Top 5 iterative pagerank centrality nodes: United_States 0.017003, 2007 0.011259, 2008 0.010662, Wikimedia_Commons 0.007094, Geographic_coordinate_system 0.007037, 
"""