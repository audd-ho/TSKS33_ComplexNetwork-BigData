from load_data import *

def train_baseline(training_data):
    """
    Uses the provided dataset to train the baseline predictor. 
    Should return three things:
    r_bar: the average rating over all users and movies
    bu: vector where the i:th entry represents the bias of the i:th user compared to r_bar
    bm: vector where the i:th entry represents the bias of the i:th movie compared to r_bar
    """
    
    A = getA(training_data)
    user_ratings = training_data[:,2]
    c = user_ratings
    b_prime = scipy.sparse.linalg.lsqr(A, c)[0]

    r_bar = np.mean(user_ratings)
    bu = b_prime[:2000]
    bm = b_prime[-1500:]

    return r_bar,bu,bm

def baseline_prediction(training_data,datasets_to_predict):
    """
    Uses the training_data to train the baseline predictor, 
    then evaluates its performance on all the datasets in the test_datas list 
    """
    r_bar,bu,bm = train_baseline(training_data)
    #print(bu.shape)
    #print(bm.shape)
    #print(len(datasets_to_predict[0]))
    #print(len(datasets_to_predict[1]))

    # Create a list with one element for each dataset in datasets_to_predict.
    # Each entry (r_hat) should be an array with the predicted ratings for all pairs of users and movies in that dataset
    r_hats = []
    for data in datasets_to_predict:
        r_hat = getA(data)@np.concatenate((bu, bm))
        r_hat[r_hat < 1] = 1
        r_hat[r_hat > 5] = 5
        r_hats.append(r_hat)

    '''
    ##method 2
    r_hats_2 = []
    for data in datasets_to_predict:
        r_hat_2 = []
        for u,m,_ in data:
            r_hat_2.append(r_bar + bu[u] + bm[m])
        r_hats_2.append(np.array(r_hat_2))
    
    print(r_hats_2[0])
    print(r_hats[0])
    print(r_hats_2[0] - r_hats[0])
    '''

    return r_hats

def get_residue_U_M(r_residual):
    U_M = np.zeros((2000, 1500))
    for u,m,r_res in r_residual:
        U_M[int(u)][int(m)] = r_res
    return U_M

def getD(U_M, u_min=1):
    #D = np.zeros((1500, 1500))
    D = np.identity(1500)
    for i in range(5): ## testing for 5 just to check the top left 5 by 5 D matrix
        for j in range(i):
            #print((i,j))
            ri = U_M[:, i]
            rj = U_M[:, j]
            #print("ri", ri.shape)
            #print("rj", rj.shape)
            common_user_presence = (ri > 0) & (rj > 0)
            u_count = np.sum(common_user_presence)
            print(((i,j), u_min))
            if u_count > u_min:
                rirj = np.transpose(ri)@rj ## or np.dot(ri[common_user_presence], rj[common_user_presence]) ## filter just for efficiency
                ri2 = np.sum(ri[common_user_presence]**2)
                rj2 = np.sum(rj[common_user_presence]**2)
                dij = rirj/np.sqrt(ri2*rj2)
                D[i][j] = D[j][i] = dij
            """
            u_count = 0
            ri2 = 0
            rj2 = 0
            for user_index in range(2000): ## no of users
                if ri[user_index] > 0 and rj[user_index] > 0:
                    ri2 += ri[user_index] ** 2
                    rj2 += rj[user_index] ** 2
                    u_count += 1
            if u_count >= u_min or u_count >= 10:
                print(u_count)
                D[i][j] = D[j][i] = rirj/np.sqrt(ri2*rj2)
            """
    return D
    
def neighborhood_prediction(training_data,datasets_to_predict,u_min=1,L=nr_movies):
    """
    Uses the training_data to train the improved predictor, 
    then evaluates its performance on all the datasets in the test_datas list 
    """

    # ========================== Create the cosine similarity matrix D ==========================

    ## R will be UxM, Users X Movies
    # R_residual_error = R_observed-R_hat_predicted
    r_hat = baseline_prediction(training_data, [training_data])[0]
    #print(training_data[:, :2].shape)
    #print((training_data[:, 2] - r_hat).shape)
    ###r_residual = np.append(training_data[:, :2], (training_data[:, 2] - r_hat).reshape(-1, 1), axis=1)
    ###U_M = get_residue_U_M(r_residual)
    print("error check 1 (if r_hat got any predicted thats not between 1 to 5, inclusive):",np.sum(r_hat < 1))
    U_M = get_residue_U_M(np.append(training_data[:, :2], r_hat.reshape(-1, 1), axis=1))
    D = getD(U_M, u_min)
    print(D)
    print(D[:5, :5])
    return 1,2

    # Uncomment the following lines to check the correctness of the D matrix for u_min = 20 in the verification dataset
    # You should get an error that is less than 1e-5
    #
    # if filename == "verification" and u_min == 20:
    #     error_in_D = np.linalg.norm(np.load('verification_D_mat.npy') - D)
    #     print("Error in D matrix: {0:.5f}\n".format(error_in_D))

    # =================== Evaluate the performance of the improved predictor ====================
    r_hats = []
    for data in datasets_to_predict:
        r_hat = 123
        r_hats.append(r_hat)

    return r_hats


def RMSE(r_hat,r): ## RMSE may not always be same for centered based or uncentered, diff number of bias and etc, just that in this case either same or very small diff, thats all!!
    # Compute the RMSE between the true ratings r and the predicted ratings r_hat
    residual = r-r_hat
    rmse = np.sqrt((np.transpose(residual)@residual)/len(r))
    return rmse

def draw_histogram(r_hat,r,name=""):
    # Create the described histogram
    r_hat = np.rint(r_hat)
    plt.hist(np.abs(r_hat-r))
    return 0



filename = "verification"# "LiU-ID","task---2" or "verification"

training_data = load_data(filename+'.training')
test_data = load_data(filename+'.test')


# ====================================== TASK 1 ======================================
print("---- baseline predictor ----")

[r_hat_baseline_training,r_hat_baseline_test] = \
    baseline_prediction(training_data,[training_data,test_data])

rmse_baseline_training = RMSE(r_hat_baseline_training,training_data[:,2])
rmse_baseline_test = RMSE(r_hat_baseline_test,test_data[:,2])

print("Training RMSE: {0:.3f}".format(rmse_baseline_training))
print("Test RMSE: {0:.3f}".format(rmse_baseline_test))

draw_histogram(r_hat_baseline_test, test_data[:,2],"Baseline Test")


# ====================================== TASK 2 ======================================
u_min = 20
L = 100
print("\n---- movie neighborhood predictor with u_min = {} and L = {} ----".format(u_min,L))

[r_hat_neighborhood_training,r_hat_neighborhood_test] = \
    neighborhood_prediction(training_data,[training_data,test_data],u_min,L)
"""
rmse_neighborhood_training = RMSE(r_hat_neighborhood_training,training_data[:,2])
rmse_neighborhood_test = RMSE(r_hat_neighborhood_test,test_data[:,2])

print("Training RMSE: {0:.3f}".format(rmse_neighborhood_training))
print("Test RMSE: {0:.3f}".format(rmse_neighborhood_test))

print("\nTraining Improvement: {0:.3f}%".format(
    (rmse_baseline_training-rmse_neighborhood_training)/rmse_baseline_training*100))
print("Test Improvement: {0:.3f}%".format(
    (rmse_baseline_test-rmse_neighborhood_test)/rmse_baseline_test*100))


"""

def baseline_prediction2(training_data,datasets_to_predict):
    """
    Uses the training_data to train the baseline predictor, 
    then evaluates its performance on all the datasets in the test_datas list 
    """
    r_bar,bu,bm = train_baseline(training_data)
    #print(bu.shape)
    #print(bm.shape)
    #print(len(datasets_to_predict[0]))
    #print(len(datasets_to_predict[1]))

    # Create a list with one element for each dataset in datasets_to_predict.
    # Each entry (r_hat) should be an array with the predicted ratings for all pairs of users and movies in that dataset
    r_hats = []
    for data in datasets_to_predict:
        r_hat = getA(data)@np.concatenate((bu, bm))
        r_hat[r_hat < 1] = 1
        r_hat[r_hat > 5] = 5
        r_hats.append(r_hat)

    ##method 2
    r_hats_2 = []
    for data in datasets_to_predict:
        r_hat_2 = []
        for u,m,_ in data:
            r_hat_2.append(r_bar + bu[u] + bm[m])
        r_hat_2 = np.array(r_hat_2)
        r_hat_2[r_hat_2 < 1] = 1
        r_hat_2[r_hat_2 > 5] = 5
        r_hats_2.append(r_hat_2)
    
    print("Matrix Least Square Prediction:", r_hats[0])

    print("Predicted value from baseline_predictor formula using averages?? (adjustments??) idk: ", r_hats_2[0])
    print("ADD ON: ", np.sum(r_hats_2[0] == 5))
    print("ADD ON: ", np.sum(r_hats_2[0] < 5))
    
    print("Difference somehow?:", r_hats_2[0] - r_hats[0])


    return r_hats[0], r_hats_2[0]

def neighborhood_prediction2(training_data,datasets_to_predict,u_min=1,L=nr_movies):
    """
    Uses the training_data to train the improved predictor, 
    then evaluates its performance on all the datasets in the test_datas list 
    """

    # ========================== Create the cosine similarity matrix D ==========================

    ## R will be UxM, Users X Movies
    # R_residual_error = R_observed-R_hat_predicted
    r_hat1, r_hat2 = baseline_prediction2(training_data, [training_data])
    #print(training_data[:, :2].shape)
    #print((training_data[:, 2] - r_hat).shape)
    print("ACTUAL SEE")
    for r_hat in (r_hat1, r_hat2):
        print(r_hat)
        r_residual = np.append(training_data[:, :2], (training_data[:, 2] - r_hat).reshape(-1, 1), axis=1)
        U_M = get_residue_U_M(r_residual)
        print(r_hat.shape)
        #U_M = get_residue_U_M(np.append(training_data[:, :2], r_hat.reshape(-1, 1), axis=1))
        D = getD(U_M, u_min)
        #print(D)
        print(D[:5, :5])
    return U_M


print("now")
#[r_hat_neighborhood_training,r_hat_neighborhood_test] = \
umm = neighborhood_prediction2(training_data,[training_data,test_data], u_min=10)
print(np.sum(umm[:, 0] != 0))