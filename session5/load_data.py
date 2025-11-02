#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TSKS33 Load data for hands-on session 5

Erik G. Larsson 2020
"""

import sys
import snap
import numpy as np
sys.path.append("/courses/TSKS33/ht2024/common-functions")
from save_Gephi_gexf import saveGephi_gexf
from save_Gephi_gexf import saveGephi_gexf_twocolors
from gen_stochblock import gen_stoch_block_2comm



### GENERATE

#G1=gen_stoch_block_2comm(700,300,3.0/700,3.0/300,0.1/(700+300))
G1=gen_stoch_block_2comm(700,300,10.0/700,10.0/300,0.3/(700+300))
G=snap.GetMxScc(G1)
snap.SaveEdgeList(G, "SB-small-network.txt")

G1=gen_stoch_block_2comm(10000,5000,3.0/10000,3.0/5000,0.1/(10000+5000))
G=snap.GetMxScc(G1)
snap.SaveEdgeList(G, "SB-large-network.txt")


### LOAD FROM FILES

#G = snap.LoadEdgeList(snap.PUNGraph, "test-network.txt", 0, 1)
#snap.SaveMatlabSparseMtx(G, "test-network.mat")

#G = snap.LoadEdgeList(snap.PUNGraph, "karate-network.txt", 0, 1)
#snap.SaveMatlabSparseMtx(G, "karate-network.mat")

#G = snap.LoadEdgeList(snap.PUNGraph, "SB-small-network.txt", 0, 1)
#snap.SaveMatlabSparseMtx(G, "SB-small-network.mat")

G = snap.LoadEdgeList(snap.PUNGraph, "SB-large-network.txt", 0, 1)
#snap.SaveMatlabSparseMtx(G, "SB-large-network.mat")

import scipy.sparse as sp


def power_method(Z_iter, Z_original): ## finding eigenvector and eigenvalue corresponding to Z_original
    N = Z_original.shape[0]
    x = np.ones((N,))
    eigenValue = 0
    for i in range(250):
        x = np.squeeze(np.asarray(x))
        x = Z_iter @ x
        x = (x / np.linalg.norm(x))
    x = np.squeeze(np.asarray(x))
    #x = x * -1
    eigenValue = (x.T @ Z_original @ x)#.min()
    #print(eigenValue)
    return eigenValue, x
"""
#Edgelist = np.array([]).reshape(0, 2)  # Initialize as an empty array with shape (0, 2)
Edgelist = np.empty((0, 2), dtype=int)  # Initialize as an empty array with shape (0, 2) and dtype=int

for edge in G.Edges():
    u, v = edge.GetSrcNId(), edge.GetDstNId()
    Edgelist = np.vstack([Edgelist, np.array([u, v], dtype=int)])
    #edges = np.append(edges, np.array([[u, v]], dtype=int), axis = 0)
if np.min(Edgelist) == 1:
    Edgelist -= 1 # python is 0 indexed
N = np.max(Edgelist)+1

# undirected
#
A_rows = np.concatenate((Edgelist[:,1], Edgelist[:,0])) 
A_cols = np.concatenate((Edgelist[:,0], Edgelist[:,1])) 
#
# directed

A_rows = Edgelist[:,1]
A_cols = Edgelist[:,0]


A_rows,A_cols = zip(*set(zip(A_rows,A_cols))) # remove duplicates
d = np.ones(len(A_rows))

A = sp.csr_array((d,(A_rows,A_cols)),shape=(N,N))
"""
import snap_scipy

A = snap_scipy.to_sparse_mat(G)
M = G.GetEdges()
K = A.sum(axis=1).reshape(-1, 1)
#K_sparse = sp.csr_matrix(K)
#KT_sparse = (np.transpose(K_sparse))
#print((np.outer(K,K)).shape)
#print(K.shape)
#print(np.transpose(K).shape)

#print(K_sparse.shape)
#print(KT_sparse.shape)
#print((K_sparse@KT_sparse).shape)

#KKT_sparse = K_sparse @ KT_sparse
#KKT_sparse = sp.csr_matrix(np.outer(K,K))
KKT_part_sparse = sp.csr_matrix((1 / (2 * M)) * K@K.T)


#K_sparse = sp.csr_matrix(K).T  # Sparse column vector of shape (n, 1)

# Compute the outer product using sparse matrix multiplication (K_sparse @ K_sparse.T)
#KKT_sparse = K_sparse @ K_sparse.T  # Resulting matrix is sparse (shape: (n, n))


#print(KKT_sparse.shape)

#exit()

Z = A - KKT_part_sparse

#print(Z)

dominant_eigenvalue, S_corresponding_eigenvector = power_method(Z, Z)

print(f"Dominant Eigenvalue(largest magnitude eigenvalue): {dominant_eigenvalue}")
print(f"Eigenvector of Dominant Eigenvalue(largest magnitude eigenvalue): {S_corresponding_eigenvector}")

largest_positive_eigenvalue, largest_positive_eigenvector = dominant_eigenvalue, S_corresponding_eigenvector
## Find Eigenvector corresponding to largest positive eigenvalue
if dominant_eigenvalue < 0:
    Z_Li = Z-dominant_eigenvalue*np.identity(Z.shape[0])
    largest_positive_eigenvalue, largest_positive_eigenvector = power_method(Z_Li, Z)

print(f"largest_positive_eigenvalue: {largest_positive_eigenvalue}")
print(f"largest_positive_eigenvector: {largest_positive_eigenvector}")

S = largest_positive_eigenvector.copy() ## for partition when doing community detection

for i in range(S.size):
    if S[i] < 0:
        S[i] = -1
    else:
        S[i] = 1

Q = 1 / (4 * M) * S.T @ Z @ S ## use the S that is after become -1 and 1!! partitioned!!

print("Modularity: ", Q)
## Task 3 Modularity is 0.0005307186660900643 and gephi is 0.402

from save_Gephi_gexf import save_csrmatrix_Gephi_gexf_twocolors
save_csrmatrix_Gephi_gexf_twocolors(A, "task4.gexf", S)


## Task 4:
"""
Dominant Eigenvalue(largest magnitude eigenvalue): 4.29319476702683
Eigenvector of Dominant Eigenvalue(largest magnitude eigenvalue): [-1.51228267e-03 -1.53480925e-03 -1.43456308e-03 ... -2.84621552e-04
 -3.10432022e-04 -7.95823644e-05]
largest_positive_eigenvalue: 4.29319476702683
largest_positive_eigenvector: [-1.51228267e-03 -1.53480925e-03 -1.43456308e-03 ... -2.84621552e-04
 -3.10432022e-04 -7.95823644e-05]
Modularity:  4.728604686565811e-05 (? maybe wrong since need use the correct S that is after -1 and 1 -ed)
"""