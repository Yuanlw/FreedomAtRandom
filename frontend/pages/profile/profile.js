const app = getApp()

Page({
  data: {
    userInfo: null,
    preferences: [],
    dislikes: [],
    history: [],
    loading: true
  },

  onLoad() {
    this.loadUserData()
  },

  onShow() {
    this.loadUserData()
  },

  loadUserData() {
    this.setData({ loading: true })
    
    // 获取用户信息
    wx.request({
      url: `${app.globalData.apiBaseUrl}/api/user/profile`,
      method: 'GET',
      header: {
        'Authorization': `Bearer ${wx.getStorageSync('token')}`
      },
      success: (res) => {
        if (res.statusCode === 200) {
          this.setData({
            userInfo: res.data.user,
            preferences: res.data.preferences,
            dislikes: res.data.dislikes,
            history: res.data.history
          })
        } else {
          wx.showToast({
            title: '获取用户信息失败',
            icon: 'none'
          })
        }
      },
      fail: () => {
        wx.showToast({
          title: '网络错误',
          icon: 'none'
        })
      },
      complete: () => {
        this.setData({ loading: false })
      }
    })
  },

  // 编辑偏好
  editPreference(e) {
    const { id } = e.currentTarget.dataset
    wx.navigateTo({
      url: `/pages/preference/edit?id=${id}&type=preference`
    })
  },

  // 编辑禁忌
  editDislike(e) {
    const { id } = e.currentTarget.dataset
    wx.navigateTo({
      url: `/pages/preference/edit?id=${id}&type=dislike`
    })
  },

  // 添加偏好
  addPreference() {
    wx.navigateTo({
      url: '/pages/preference/edit?type=preference'
    })
  },

  // 添加禁忌
  addDislike() {
    wx.navigateTo({
      url: '/pages/preference/edit?type=dislike'
    })
  },

  // 查看历史详情
  viewHistoryDetail(e) {
    const { id } = e.currentTarget.dataset
    wx.navigateTo({
      url: `/pages/history/detail?id=${id}`
    })
  },

  // 清除历史记录
  clearHistory() {
    wx.showModal({
      title: '提示',
      content: '确定要清除所有历史记录吗？',
      success: (res) => {
        if (res.confirm) {
          wx.request({
            url: `${app.globalData.apiBaseUrl}/api/user/history/clear`,
            method: 'POST',
            header: {
              'Authorization': `Bearer ${wx.getStorageSync('token')}`
            },
            success: (res) => {
              if (res.statusCode === 200) {
                this.setData({ history: [] })
                wx.showToast({
                  title: '清除成功',
                  icon: 'success'
                })
              } else {
                wx.showToast({
                  title: '清除失败',
                  icon: 'none'
                })
              }
            },
            fail: () => {
              wx.showToast({
                title: '网络错误',
                icon: 'none'
              })
            }
          })
        }
      }
    })
  },

  // 退出登录
  logout() {
    wx.showModal({
      title: '提示',
      content: '确定要退出登录吗？',
      success: (res) => {
        if (res.confirm) {
          wx.removeStorageSync('token')
          wx.removeStorageSync('userInfo')
          wx.reLaunch({
            url: '/pages/login/login'
          })
        }
      }
    })
  }
}) 