const app = getApp()

Page({
  data: {
    location: null,
    restaurants: [],
    wheelRotation: 0,
    isSpinning: false,
    selectedRestaurant: null,
    loading: false
  },

  onLoad() {
    this.getLocation()
    this.loadRestaurants()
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
        this.getLocationInfo(res.latitude, res.longitude)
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

  getLocationInfo(latitude, longitude) {
    wx.request({
      url: `${app.globalData.apiBaseUrl}/api/location`,
      method: 'GET',
      data: {
        latitude,
        longitude
      },
      success: (res) => {
        // 修复：移除对 res.data.code 的检查，直接处理数据
        this.setData({
          location: {
            ...this.data.location,
            address: res.data.address || res.data.formatted_address
          }
        })
      }
    })
  },

  chooseLocation() {
    wx.chooseLocation({
      success: (res) => {
        this.setData({
          location: {
            latitude: res.latitude,
            longitude: res.longitude,
            address: res.address
          }
        })
        this.loadRestaurants()
      }
    })
  },

  loadRestaurants() {
    this.setData({ loading: true })
    
    // 修复：构造正确的请求体数据
    const requestData = {
      location: {
        latitude: this.data.location.latitude,
        longitude: this.data.location.longitude
      },
      limit: 8
    }
    
    wx.request({
      url: `${app.globalData.apiBaseUrl}/api/recommendations`,
      method: 'POST',
      data: requestData,
      success: (res) => {
        // 修复：处理后端返回的推荐数据结构
        const restaurants = res.data.map((recommendation, index) => ({
          ...recommendation.restaurant,
          score: recommendation.score,
          angle: (360 / res.data.length) * index
        }))
        this.setData({
          restaurants,
          loading: false
        })
      },
      fail: () => {
        this.setData({ loading: false })
        wx.showToast({
          title: '加载餐厅失败',
          icon: 'none'
        })
      }
    })
  },

  spinWheel() {
    if (this.data.isSpinning) return
    
    this.setData({ isSpinning: true })
    
    // 随机旋转角度（5-10圈）
    const randomRotation = Math.floor(Math.random() * 1800) + 1800
    this.setData({
      wheelRotation: this.data.wheelRotation + randomRotation
    })

    // 3秒后停止旋转
    setTimeout(() => {
      this.setData({ isSpinning: false })
      this.selectRestaurant()
    }, 3000)
  },

  selectRestaurant() {
    // 计算最终选中的餐厅
    const totalRotation = this.data.wheelRotation % 360
    const anglePerRestaurant = 360 / this.data.restaurants.length
    const selectedIndex = Math.floor(totalRotation / anglePerRestaurant)
    
    this.setData({
      selectedRestaurant: this.data.restaurants[selectedIndex]
    })
  },

  refreshRestaurants() {
    this.loadRestaurants()
  },

  goToMap() {
    if (!this.data.selectedRestaurant) return
    
    wx.openLocation({
      latitude: this.data.selectedRestaurant.location.latitude,
      longitude: this.data.selectedRestaurant.location.longitude,
      name: this.data.selectedRestaurant.name,
      address: this.data.selectedRestaurant.address
    })
  },

  shareResult() {
    if (!this.data.selectedRestaurant) return
    
    wx.showShareMenu({
      withShareTicket: true,
      menus: ['shareAppMessage', 'shareTimeline']
    })
  },

  onShareAppMessage() {
    return {
      title: `我决定去${this.data.selectedRestaurant.name}吃饭！`,
      path: '/pages/index/index',
      imageUrl: this.data.selectedRestaurant.image
    }
  }
})