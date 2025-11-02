import numpy as np

my_D = np.load("my_D.npy")
their_D = np.load("their_D.npy")
actual_D = np.load("verification_D_mat.npy")

print("my D:", my_D)
print()
print("their D:", their_D)
print()
print("actual D:", actual_D)
print()
ma_diff_D = my_D-actual_D
mt_diff_D = my_D-their_D
ta_diff_D = their_D-actual_D
print("ma Diff:", ma_diff_D)
print("mt Diff:", mt_diff_D)
print("ta Diff:", ta_diff_D)

'''
try_D = []
summ = 0

for i in range(1500):
    for j in range(i):
        try_D.append((ma_diff_D[i][j], (i,j)))
        summ += ma_diff_D[i][j]

flat_diff_D = ma_diff_D.flatten()
sorted_flat_diff_D = np.sort(flat_diff_D)[::-1]
print("Sorted Diff:", sorted_flat_diff_D)

try_D.sort(reverse=True)

print("helps:", try_D[:100])
print("sum:", summ)
'''
error_in_D = np.linalg.norm(actual_D-their_D)
print("Their Error in D matrix: {0:.5f}\n".format(error_in_D))


print(their_D[:5,:5])
print(my_D[:5,:5])
print(actual_D[:5,:5])

print(np.linalg.norm(my_D-their_D))


my_r_tilde = np.load("my_r_tilde.npy")
their_r_tilde = np.load("their_r_tilde.npy")


print("r_tilde comparison", np.linalg.norm(my_r_tilde-their_r_tilde))

print(np.sort((my_r_tilde-their_r_tilde).flatten())[::])

m_rhat = np.load("my_rhat_baseline.npy")
t_rhat = np.load("their_rhat_baseline.npy")

print(np.sum((m_rhat-t_rhat) != 0))