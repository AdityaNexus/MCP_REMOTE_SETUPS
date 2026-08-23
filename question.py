arr = [2,4,5,7,9]

def two_pointer(arr):
    count = 0
    l = 0
    r= len(arr) -1
    while l<r:
        sum = arr[l] + arr[r]
        if sum == 9:
            count+=1
            l+=1
            r-=1
        elif 9<sum:
            r-=1
        else:
            l+=1
    return count
        
#print(two_pointer(arr))

arr1 = [0,0,0,5,6,2,1,8,4,0,0,0,  2, 4,199,153634375,0,0,14]

def move_zero(arr):
    l = 0
    r= len(arr)-1
    while l<r:
        if arr[l] == 0:
            if arr[r]!=0:
                arr[l],arr[r] = arr[r],arr[l]
                r-=1
                l+=1
            else:
                r-=1
            
        else:
         l+=1
    return arr

print(move_zero(arr1))