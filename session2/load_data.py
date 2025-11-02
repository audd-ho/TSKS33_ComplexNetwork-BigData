import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg
from matplotlib import pyplot as plt

filename = "verification"
nr_users = 2000
nr_movies = 1500

def load_data(name):
    data = np.genfromtxt(name,delimiter=',',dtype=int)
    data[:,0:2] -= 1
    return data

def getA(data):
    nr_ratings = len(data)

    r = np.concatenate((np.arange(nr_ratings,dtype=int), np.arange(nr_ratings,dtype=int)))
    c = np.concatenate((data[:,0], data[:,1]+nr_users))
    d = np.ones((2*nr_ratings,))

    A = sp.csr_matrix((d,(r,c)),shape=(nr_ratings,nr_users+nr_movies))

    return A

training_data = load_data(filename+'.training')
test_data = load_data(filename+'.test')

'''
print(training_data)

A = getA(training_data)
user_ratings = training_data[:,2]
user_ratings_mean = np.mean(user_ratings)

c = user_ratings
b_prime = scipy.sparse.linalg.lsqr(A, c)[0]

bu = b_prime[:2000]
bm = b_prime[-1500:]

print()

print(f"A: {A}")
print(f"user_ratings: {user_ratings}")
print(f"user_ratings_mean: {user_ratings_mean}")
print(f"c: {c}")
print(f"b_prime: {b_prime}")
print(f"b_prime shape: {b_prime.shape}")
print(f"bu: {bu}")
print(f"bu shape: {bu.shape}")
print(f"bm: {bm}")
print(f"bm shape: {bm.shape}")

train_user_ratings = training_data[:,2]
test_user_ratings = test_data[:,2]

A_train = getA(training_data)
A_test = getA(test_data)

## RMSE ## unsure if this calculates it properly or anything?? ## feel like doing something wrong here??
c_mean_deviation = user_ratings-user_ratings_mean
b_prime_mean_deviation = scipy.sparse.linalg.lsqr(A, c_mean_deviation)[0]

idk_RSME_train_Atrain_b = np.round(A_train@b_prime_mean_deviation, decimals=3) ## IDK
idk_RSME_test_Atrain_b = np.round(A_test@b_prime_mean_deviation, decimals=3) ## IDK

print(f"RSME_train_Atrain_b: {idk_RSME_train_Atrain_b}") ## IDK
print(f"RSME_test_Atrain_b: {idk_RSME_test_Atrain_b}") ## IDK

plt.hist(idk_RSME_test_Atrain_b)
plt.savefig("task1_mean_deviation_histogram.png")
plt.show()

## prediction
#c_prediction = user_ratings ## predict actual user rating, ask about the need of "-avg"
#b_prime_prediction = scipy.sparse.linalg.lsqr(A, c_prediction)[0]

predicted_train_Atrain_b = A_train@b_prime ##predicted for train

predicted_train_Atrain_b[predicted_train_Atrain_b < 1] = 1
predicted_train_Atrain_b[predicted_train_Atrain_b > 5] = 5
train_residual = predicted_train_Atrain_b-train_user_ratings
RMSE_train = np.round(np.sqrt((np.transpose(train_residual)@train_residual)/len(training_data)), decimals=3)
print("RMSE_train: ", RMSE_train)

#abs_train_deviations = np.round(np.abs(train_residual), decimals=3)

predicted_test_Atest_b = A_test@b_prime ##predicted for test
predicted_test_Atest_b[predicted_test_Atest_b < 1] = 1
predicted_test_Atest_b[predicted_test_Atest_b > 5] = 5
test_residual = predicted_test_Atest_b-test_user_ratings
RMSE_test = np.round(np.sqrt((np.transpose(test_residual)@test_residual)/len(test_data)), decimals=3)
print("RMSE_test: ", RMSE_test)

#abs_test_deviations = np.round(np.abs(test_residual), decimals=3)

#print(f"abs_train_deviations: {abs_train_deviations}")
#print(f"abs_test_deviations: {abs_test_deviations}")


predicted_train_Atrain_b_integer = np.rint(predicted_train_Atrain_b)
abs_integer_deviation_train = np.abs(predicted_train_Atrain_b_integer-train_user_ratings)
print(f"abs_integer_deviation_train: {abs_integer_deviation_train}")

predicted_test_Atest_b = np.rint(predicted_test_Atest_b)
abs_integer_deviation_test = np.abs(predicted_test_Atest_b-test_user_ratings)
print(f"abs_integer_deviation_test: {abs_integer_deviation_test}")

plt.hist(abs_integer_deviation_test)
plt.savefig("task1_deviation_histogram.png")
plt.show()
'''