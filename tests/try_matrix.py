#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TSKS33 Hands-on session 1

Erik G. Larsson 2018-2020
David Nordlund, Martin Andersson, edited 2024
"""

import time

import sys
import snap

TPATH = "/courses/TSKS33/ht2024/data/"

G = snap.LoadEdgeList(snap.PUNGraph, TPATH + "amazon0302.txt", 0, 1)

start_time1 = time.time()

t = snap.GetTriadsAll(G,-1)
print ("Number of triangles", t[0])
print ("Number of connected triples",t[0]*3+t[2])
print ("Number of three-stars", 143768700)

end_time1 = time.time()

execution_time1 = end_time1 - start_time1
print(f"Execution Time 1 (Library): {execution_time1} seconds")

import numpy as np
import scipy.sparse as sp

Edgelist = np.genfromtxt(TPATH + 'amazon0302.txt', dtype=int)
if np.min(Edgelist) == 1:
    Edgelist -= 1 # python is 0 indexed
N = np.max(Edgelist)+1


# undirected
#"""
A_rows = np.concatenate((Edgelist[:,1], Edgelist[:,0])) 
A_cols = np.concatenate((Edgelist[:,0], Edgelist[:,1])) 
#"""
# directed
"""
A_rows = Edgelist[:,1]
A_cols = Edgelist[:,0]
"""

A_rows,A_cols = zip(*set(zip(A_rows,A_cols))) # remove duplicates
d = np.ones(len(A_rows))

A = sp.csr_array((d,(A_rows,A_cols)),shape=(N,N))

start_time2 = time.time()

closed_walk_3 = A@A@A

u = np.ones(N)

#k3 = (np.transpose(u)@(closed_walk_3)@u)/N
#k2 = (np.transpose(u)@(A@A)@u)/N
#k1 = (np.transpose(u)@(A)@u)/N

k = A@u
print(Edgelist)
print(type(Edgelist))
print(type(Edgelist[0]))


#print(A_rows)
#print(A_cols)



#print(A)
list_of_edge_tuples = [(0, 2), (1, 3), (1, 4), (2, 1), (3, 0), (4,4)]
EL = np.array([np.array(edge_tuple) for edge_tuple in list_of_edge_tuples])
print(EL)

n_A_rows = np.concatenate((EL[:,1], EL[:,0])) 
n_A_cols = np.concatenate((EL[:,0], EL[:,1])) 

print(n_A_rows)
print(n_A_cols)