const app = getApp()

Page({
  data: {
    history: null,
    loading: true
  },

  onLoad(options) {
    if (options.id) {
      this.loadHistoryDetail(options.id)
    }
  },

  loadHistoryDetail(id) {
    this.setData({ loading: true })
    
    wx.request({
      url: `${app.globalData.apiBaseUrl}/api/user/history/${id}`,
      method: 'GET',
      header: {
        'Authorization': `Bearer ${wx.getStorageSync('token')}`
      },
      success: (res) => {
        if (res.statusCode === 200) {
          this.setData({
            history: res.data
          })
        } else {
          wx.showToast({
            title: '获取历史记录失败',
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

  openMap() {
    if (!this.data.history) return

    const { latitude, longitude } = this.data.history.location
    wx.openLocation({
      latitude,
      longitude,
      name: this.data.history.restaurantName,
      address: this.data.history.address
    })
  },

  onShareAppMessage() {
    if (!this.data.history) return

    return {
      title: `我在"吃饭自由"发现了一家不错的餐厅：${this.data.history.restaurantName}`,
      path: `/pages/history/detail?id=${this.data.history.id}`,
      imageUrl: this.data.history.restaurantImage
    }
  }
}) 