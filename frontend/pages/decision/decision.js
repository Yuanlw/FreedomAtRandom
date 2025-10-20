Page({
  data: {
    mode: 'wheel', // 'wheel' or 'card'
    restaurants: [],
    wheelRotation: 0,
    currentIndex: 0,
    showResult: false,
    selectedRestaurant: null,
    location: null,
    isManualLocation: false,
    manualLocation: '',
    isLoading: false,
    error: null
  },

  onLoad(options) {
    this.setData({
      mode: options.mode || 'wheel'
    });
    this.getLocation();
  },

  // 获取推荐结果
  getRecommendations() {
    if (this.data.isLoading) return;
    
    this.setData({ isLoading: true, error: null });
    
    // 获取用户偏好
    const preferences = wx.getStorageSync('preferences') || [];
    const dislikes = wx.getStorageSync('dislikes') || [];
    const budget = wx.getStorageSync('budget');
    
    // 检查是否有位置信息
    if (!this.data.location) {
      this.setData({
        isLoading: false,
        error: '请先设置位置信息'
      });
      return;
    }
    
    // 调用推荐API
    wx.request({
      url: 'YOUR_API_URL/recommendations',
      method: 'POST',
      data: {
        location: this.data.location,
        preferences,
        dislikes,
        budget,
        mode: this.data.mode
      },
      success: (res) => {
        if (res.statusCode === 200) {
          // 缓存推荐结果
          wx.setStorageSync('lastRecommendations', res.data.recommendations);
          wx.setStorageSync('lastRecommendationTime', Date.now());
          
          this.setData({
            restaurants: res.data.recommendations,
            isLoading: false
          });
        } else {
          this.setData({
            error: '获取推荐失败',
            isLoading: false
          });
        }
      },
      fail: () => {
        // 尝试使用缓存的推荐结果
        const lastRecommendations = wx.getStorageSync('lastRecommendations');
        const lastRecommendationTime = wx.getStorageSync('lastRecommendationTime');
        
        if (lastRecommendations && Date.now() - lastRecommendationTime < 3600000) { // 1小时内
          this.setData({
            restaurants: lastRecommendations,
            isLoading: false
          });
        } else {
          this.setData({
            error: '网络错误，请稍后重试',
            isLoading: false
          });
        }
      }
    });
  },

  // 转盘旋转
  spinWheel() {
    if (this.data.restaurants.length === 0) {
      this.getRecommendations();
      return;
    }
    
    const randomRotation = Math.floor(Math.random() * 360) + 720; // 至少转两圈
    this.setData({
      wheelRotation: this.data.wheelRotation + randomRotation
    });

    // 3秒后显示结果
    setTimeout(() => {
      const selectedIndex = Math.floor(Math.random() * this.data.restaurants.length);
      this.showResult(this.data.restaurants[selectedIndex]);
    }, 3000);
  },

  // 卡片滑动
  onSwiperChange(e) {
    this.setData({
      currentIndex: e.detail.current
    });
  },

  // 不喜欢当前餐厅
  dislike() {
    if (this.data.restaurants.length <= 1) {
      this.getRecommendations();
      return;
    }
    
    // 移除当前餐厅
    const restaurants = this.data.restaurants.filter((_, index) => index !== this.data.currentIndex);
    this.setData({
      restaurants,
      currentIndex: Math.min(this.data.currentIndex, restaurants.length - 1)
    });
  },

  // 喜欢当前餐厅
  like() {
    this.showResult(this.data.restaurants[this.data.currentIndex]);
  },

  // 显示结果
  showResult(restaurant) {
    this.setData({
      showResult: true,
      selectedRestaurant: restaurant
    });
    
    // 保存到历史记录
    this.saveToHistory(restaurant);
  },

  // 保存到历史记录
  saveToHistory(restaurant) {
    const history = wx.getStorageSync('history') || [];
    history.unshift({
      restaurant,
      timestamp: Date.now(),
      location: this.data.location
    });
    
    // 只保留最近100条记录
    if (history.length > 100) {
      history.pop();
    }
    
    wx.setStorageSync('history', history);
  },

  // 导航到地图
  navigateToMap() {
    wx.openLocation({
      latitude: this.data.selectedRestaurant.location.latitude,
      longitude: this.data.selectedRestaurant.location.longitude,
      name: this.data.selectedRestaurant.name,
      address: this.data.selectedRestaurant.address
    });
  },

  // 分享结果
  shareResult() {
    wx.showShareMenu({
      withShareTicket: true
    });
  },

  onShareAppMessage() {
    return {
      title: `我决定去${this.data.selectedRestaurant.name}吃饭！`,
      path: '/pages/index/index',
      imageUrl: this.data.selectedRestaurant.image
    };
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
        });
        this.getRecommendations();
      },
      fail: () => {
        this.setData({
          error: '获取位置失败，请手动输入位置'
        });
      }
    });
  },

  toggleLocationMode() {
    this.setData({
      isManualLocation: !this.data.isManualLocation
    });
  },

  inputManualLocation(e) {
    this.setData({
      manualLocation: e.detail.value
    });
  },

  confirmManualLocation() {
    if (!this.data.manualLocation) {
      wx.showToast({
        title: '请输入位置',
        icon: 'none'
      });
      return;
    }
    
    // 调用地图API获取经纬度
    wx.request({
      url: 'https://api.map.baidu.com/geocoding/v3/',
      data: {
        address: this.data.manualLocation,
        output: 'json',
        ak: 'YOUR_BAIDU_MAP_AK'
      },
      success: (res) => {
        if (res.data.status === 0) {
          const location = res.data.result.location;
          this.setData({
            location: {
              latitude: location.lat,
              longitude: location.lng
            },
            isManualLocation: false
          });
          this.getRecommendations();
        } else {
          wx.showToast({
            title: '位置解析失败',
            icon: 'none'
          });
        }
      }
    });
  }
}); 