const app = getApp()

Page({
  data: {
    roomCode: '',
    location: null,
    loading: false,
    userInfo: null
  },

  onLoad() {
    this.setData({
      userInfo: app.globalData.userInfo
    })
    this.getLocation()
  },

  getLocation() {
    wx.getLocation({
      type: 'gcj02',
      success: (res) => {
        this.setData({
          location: {
            latitude: res.latitude,
            longitude: res.longitude
          }
        })
      },
      fail: (err) => {
        console.error('获取位置失败:', err)
        wx.showToast({
          title: '获取位置失败',
          icon: 'none'
        })
      }
    })
  },

  createRoom() {
    if (!this.data.location) {
      wx.showToast({
        title: '请先获取位置',
        icon: 'none'
      })
      return
    }

    if (!this.data.userInfo) {
      wx.showToast({
        title: '请先登录',
        icon: 'none'
      })
      return
    }

    this.setData({ loading: true })

    // 创建房间
    wx.request({
      url: `${app.globalData.apiBaseUrl}/api/v1/rooms`,
      method: 'POST',
      data: {
        created_by: this.data.userInfo ? this.data.userInfo.id : null, // 使用实际的用户ID
        location: this.data.location
      },
      success: (res) => {
        if (res.data.id) {
          // 创建成功，跳转到房间页面
          wx.navigateTo({
            url: `/pages/room/detail?roomId=${res.data.id}&roomCode=${res.data.room_code}`
          })
        } else {
          wx.showToast({
            title: '创建房间失败',
            icon: 'none'
          })
        }
      },
      fail: (err) => {
        console.error('创建房间失败:', err)
        wx.showToast({
          title: '创建房间失败',
          icon: 'none'
        })
      },
      complete: () => {
        this.setData({ loading: false })
      }
    })
  },

  onShareAppMessage() {
    return {
      title: '快来帮我一起选餐厅！',
      path: '/pages/room/create'
    }
  }
})