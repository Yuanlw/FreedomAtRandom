const app = getApp()

Page({
  data: {
    location: null,
    weather: null,
    modes: [
      {
        id: 1,
        name: '随机选择',
        description: '完全随机选择一家餐厅',
        icon: '/assets/icons/random.png'
      },
      {
        id: 2,
        name: '智能推荐',
        description: '根据您的偏好智能推荐',
        icon: '/assets/icons/smart.png'
      },
      {
        id: 3,
        name: '多人决策',
        description: '和朋友一起选择餐厅',
        icon: '/assets/icons/group.png'
      }
    ],
    loading: false,
    retryCount: 0,
    maxRetries: 3,
    retryDelay: 2000
  },

  onLoad() {
    this.getLocation()
  },

  getLocation() {
    if (this.data.retryCount >= this.data.maxRetries) {
      wx.showModal({
        title: '提示',
        content: '无法获取位置信息，将使用默认城市北京',
        showCancel: false,
        success: () => {
          this.setData({
            location: {
              latitude: 39.9042,  // 默认北京位置
              longitude: 116.4074,
              address: '北京市'
            }
          })
          // 延迟一小段时间确保位置信息已设置
          setTimeout(() => {
            this.getLocationInfo(39.9042, 116.4074)
            this.getWeatherInfo(39.9042, 116.4074)
          }, 100)
        }
      })
      return
    }

    wx.getLocation({
      type: 'gcj02',
      isHighAccuracy: true,
      success: (res) => {
        this.setData({
          location: {
            latitude: res.latitude,
            longitude: res.longitude
          },
          retryCount: 0  // 重置重试计数
        })
        // 延迟一小段时间确保位置信息已设置
        setTimeout(() => {
          this.getLocationInfo(res.latitude, res.longitude)
          this.getWeatherInfo(res.latitude, res.longitude)
        }, 100)
      },
      fail: (err) => {
        console.error('获取位置失败:', err)
        this.setData({ retryCount: this.data.retryCount + 1 })
        
        // 显示重试提示
        wx.showToast({
          title: `获取位置失败，${this.data.maxRetries - this.data.retryCount}次后使用默认城市北京`,
          icon: 'none',
          duration: 2000
        })
        
        // 延迟重试
        setTimeout(() => {
          this.getLocation()
        }, this.data.retryDelay)
      }
    })
  },

  getLocationInfo(latitude, longitude) {
    wx.request({
      url: `${app.globalData.apiBaseUrl}/api/v1/map/reverse-geocoding`,
      method: 'POST',
      data: { latitude, longitude },
      success: (res) => {
        if (res.data.code === 0) {
          this.setData({
            location: {
              ...this.data.location,
              address: res.data.data.address
            }
          })
        } else {
          console.warn('获取地址信息失败:', res.data.message)
        }
      },
      fail: (err) => {
        console.error('获取地址失败:', err)
        // 不显示错误提示，使用默认地址
        this.setData({
          location: {
            ...this.data.location,
            address: '北京市'
          }
        })
      }
    })
  },

  getWeatherInfo(latitude, longitude) {
    wx.request({
      url: `${app.globalData.apiBaseUrl}/api/v1/weather`,
      method: 'POST',
      data: { latitude, longitude },
      success: (res) => {
        if (res.data.code === 0) {
          this.setData({
            weather: res.data.data
          })
        } else {
          console.warn('获取天气信息失败:', res.data.message)
          // 使用默认天气信息
          this.setData({
            weather: {
              temperature: 20,
              weather: '晴',
              humidity: 50
            }
          })
        }
      },
      fail: (err) => {
        console.error('获取天气失败:', err)
        // 使用默认天气信息
        this.setData({
          weather: {
            temperature: 20,
            weather: '晴',
            humidity: 50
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
        this.getWeatherInfo(res.latitude, res.longitude)
      }
    })
  },

  selectMode(e) {
    if (!this.data.location) {
      wx.showToast({
        title: '请先选择位置',
        icon: 'none'
      })
      return
    }

    const modeId = e.currentTarget.dataset.id
    const mode = this.data.modes.find(m => m.id === modeId)
    
    if (!mode) return

    this.setData({ loading: true })

    // 根据模式ID跳转到对应页面
    switch (modeId) {
      case 1:
        wx.navigateTo({
          url: '/pages/random/index',
          complete: () => {
            this.setData({ loading: false })
          }
        })
        break
      case 2:
        wx.navigateTo({
          url: '/pages/smart/index',
          complete: () => {
            this.setData({ loading: false })
          }
        })
        break
      case 3:
        wx.navigateTo({
          url: '/pages/room/create',
          complete: () => {
            this.setData({ loading: false })
          }
        })
        break
    }
  },

  goToPreferences() {
    wx.navigateTo({
      url: '/pages/preference/preference'
    })
  },

  onPullDownRefresh() {
    this.setData({ retryCount: 0 })
    this.getLocation()
    wx.stopPullDownRefresh()
  }
})