const app = getApp()

Page({
  data: {
    roomId: null,
    recommendations: [],
    loading: false
  },

  onLoad(options) {
    this.setData({
      roomId: options.roomId
    })
    
    if (this.data.roomId) {
      this.loadRecommendations()
    }
  },

  loadRecommendations() {
    this.setData({ loading: true })
    
    // 获取推荐结果
    wx.request({
      url: `${app.globalData.apiBaseUrl}/api/v1/rooms/${this.data.roomId}/recommendations`,
      method: 'POST',
      data: {
        room_id: this.data.roomId,
        limit: 5
      },
      success: (res) => {
        if (res.data) {
          this.setData({
            recommendations: res.data
          })
        }
      },
      fail: (err) => {
        console.error('获取推荐结果失败:', err)
        wx.showToast({
          title: '获取推荐结果失败',
          icon: 'none'
        })
      },
      complete: () => {
        this.setData({ loading: false })
      }
    })
  },

  goToMap(e) {
    const dataset = e.currentTarget.dataset
    const restaurant = this.data.recommendations.find(r => r.restaurant_id == dataset.restaurantId)
    
    if (restaurant) {
      // 从全局数据获取餐厅的详细位置信息
      wx.openLocation({
        latitude: restaurant.latitude || 39.9042,
        longitude: restaurant.longitude || 116.4074,
        name: restaurant.restaurant_name,
        address: restaurant.address || ''
      })
    }
  },

  shareResult() {
    wx.showShareMenu({
      withShareTicket: true,
      menus: ['shareAppMessage', 'shareTimeline']
    })
  },

  onShareAppMessage() {
    return {
      title: '我们通过多人决策选出了餐厅！',
      path: '/pages/index/index'
    }
  }
})