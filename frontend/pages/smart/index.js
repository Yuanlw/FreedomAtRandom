const app = getApp()

Page({
  data: {
    location: null,
    availableTags: [
      '中餐', '西餐', '日料', '韩餐', '火锅', '烧烤', 
      '快餐', '甜品', '咖啡', '酒吧', '素食', '海鲜'
    ],
    selectedTags: [],
    priceRange: [0, 200],
    restaurants: [],
    currentIndex: 0,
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

  toggleTag(e) {
    const tag = e.currentTarget.dataset.tag
    const selectedTags = [...this.data.selectedTags]
    const index = selectedTags.indexOf(tag)
    
    if (index === -1) {
      selectedTags.push(tag)
    } else {
      selectedTags.splice(index, 1)
    }
    
    this.setData({ selectedTags })
    this.loadRestaurants()
  },

  updateMinPrice(e) {
    const minPrice = e.detail.value
    if (minPrice >= this.data.priceRange[1]) return
    
    this.setData({
      priceRange: [minPrice, this.data.priceRange[1]]
    })
    this.loadRestaurants()
  },

  updateMaxPrice(e) {
    const maxPrice = e.detail.value
    if (maxPrice <= this.data.priceRange[0]) return
    
    this.setData({
      priceRange: [this.data.priceRange[0], maxPrice]
    })
    this.loadRestaurants()
  },

  loadRestaurants() {
    this.setData({ loading: true })
    
    // 修复：构造正确的请求体数据
    const requestData = {
      location: {
        latitude: this.data.location.latitude,
        longitude: this.data.location.longitude
      },
      preferences: this.data.selectedTags,
      budget: this.data.priceRange[1], // 使用最高价格作为预算
      limit: 10
    }
    
    wx.request({
      url: `${app.globalData.apiBaseUrl}/api/recommendations`,
      method: 'POST',
      data: requestData,
      success: (res) => {
        // 修复：处理后端返回的推荐数据结构
        const restaurants = res.data.map((recommendation) => recommendation.restaurant)
        this.setData({
          restaurants: restaurants,
          currentIndex: 0,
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

  selectRestaurant(e) {
    const index = e.currentTarget.dataset.index
    this.setData({
      currentIndex: index
    })
  },

  dislikeRestaurant() {
    if (this.data.currentIndex >= this.data.restaurants.length - 1) {
      this.loadRestaurants()
      return
    }
    
    this.setData({
      currentIndex: this.data.currentIndex + 1
    })
  },

  likeRestaurant() {
    const restaurant = this.data.restaurants[this.data.currentIndex]
    this.setData({
      selectedRestaurant: restaurant
    })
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