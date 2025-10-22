const app = getApp()

Page({
  data: {
    roomId: null,
    roomCode: null,
    roomInfo: null,
    participants: [],
    restaurants: [],
    votes: {},
    userInfo: null,
    loading: false,
    selectedRestaurant: null
  },

  onLoad(options) {
    this.setData({
      roomId: options.roomId,
      roomCode: options.roomCode,
      userInfo: app.globalData.userInfo
    })
    
    if (this.data.roomId) {
      this.loadRoomInfo()
      this.loadRestaurants()
    }
  },

  loadRoomInfo() {
    this.setData({ loading: true })
    
    // 获取房间信息
    wx.request({
      url: `${app.globalData.apiBaseUrl}/api/v1/rooms/${this.data.roomCode}/info`,
      method: 'GET',
      success: (res) => {
        // 修复：移除对 res.data.code 的检查，直接处理数据
        if (res.data.room) {
          this.setData({
            roomInfo: res.data.room,
            participants: res.data.participants
          })
        }
      },
      fail: (err) => {
        console.error('获取房间信息失败:', err)
        wx.showToast({
          title: '获取房间信息失败',
          icon: 'none'
        })
      },
      complete: () => {
        this.setData({ loading: false })
      }
    })
  },

  loadRestaurants() {
    if (!this.data.roomInfo || !this.data.roomInfo.location) return
    
    this.setData({ loading: true })
    
    // 加载附近的餐厅
    const requestData = {
      location: {
        latitude: this.data.roomInfo.location.lat, // 注意字段名可能不同
        longitude: this.data.roomInfo.location.lng
      },
      limit: 10
    }
    
    wx.request({
      url: `${app.globalData.apiBaseUrl}/api/recommendations`,
      method: 'POST',
      data: requestData,
      success: (res) => {
        // 修复：移除对 res.data.code 的检查，处理实际数据结构
        const restaurants = res.data.map((recommendation) => recommendation.restaurant)
        this.setData({
          restaurants: restaurants
        })
      },
      fail: (err) => {
        console.error('加载餐厅失败:', err)
        wx.showToast({
          title: '加载餐厅失败',
          icon: 'none'
        })
      },
      complete: () => {
        this.setData({ loading: false })
      }
    })
  },

  joinRoom() {
    if (!this.data.roomCode || !this.data.userInfo) {
      wx.showToast({
        title: '缺少必要信息',
        icon: 'none'
      })
      return
    }

    this.setData({ loading: true })

    // 加入房间
    wx.request({
      url: `${app.globalData.apiBaseUrl}/api/v1/rooms/join`,
      method: 'POST',
      data: {
        room_code: this.data.roomCode,
        user_id: this.data.userInfo ? this.data.userInfo.id : null, // 使用实际的用户ID
        name: this.data.userInfo.nickName || '匿名用户'
      },
      success: (res) => {
        // 修复：移除对 res.data.code 的检查，直接处理数据
        if (res.data.id) {
          wx.showToast({
            title: '加入房间成功',
            icon: 'success'
          })
          this.loadRoomInfo()
        } else {
          wx.showToast({
            title: '加入房间失败',
            icon: 'none'
          })
        }
      },
      fail: (err) => {
        console.error('加入房间失败:', err)
        wx.showToast({
          title: '加入房间失败',
          icon: 'none'
        })
      },
      complete: () => {
        this.setData({ loading: false })
      }
    })
  },

  vote(e) {
    const dataset = e.currentTarget.dataset
    const restaurantId = dataset.restaurantId
    const voteType = dataset.voteType
    
    // 获取当前参与者的ID
    const participantId = this.data.participants.find(p => p.user_id === (this.data.userInfo ? this.data.userInfo.id : null))?.id || 1
    
    this.setData({ loading: true })

    // 提交投票
    wx.request({
      url: `${app.globalData.apiBaseUrl}/api/v1/rooms/${this.data.roomId}/vote`,
      method: 'POST',
      data: {
        room_id: this.data.roomId,
        participant_id: participantId,
        restaurant_id: restaurantId,
        vote_type: voteType
      },
      success: (res) => {
        // 修复：移除对 res.data.code 的检查，直接处理数据
        if (res.data.id) {
          wx.showToast({
            title: '投票成功',
            icon: 'success'
          })
          
          // 更新本地投票状态
          const votes = this.data.votes
          votes[`${participantId}-${restaurantId}`] = voteType
          this.setData({ votes })
        } else {
          wx.showToast({
            title: '投票失败',
            icon: 'none'
          })
        }
      },
      fail: (err) => {
        console.error('投票失败:', err)
        wx.showToast({
          title: '投票失败',
          icon: 'none'
        })
      },
      complete: () => {
        this.setData({ loading: false })
      }
    })
  },

  showResults() {
    this.setData({ loading: true })

    // 获取推荐结果
    wx.request({
      url: `${app.globalData.apiBaseUrl}/api/v1/rooms/${this.data.roomId}/recommendations`,
      method: 'POST',
      data: {
        room_id: this.data.roomId,
        limit: 3
      },
      success: (res) => {
        // 修复：移除对 res.data.code 的检查，直接处理数据
        if (res.data && res.data.length > 0) {
          // 显示结果页面
          wx.navigateTo({
            url: `/pages/room/result?roomId=${this.data.roomId}`
          })
        } else {
          wx.showToast({
            title: '暂无推荐结果',
            icon: 'none'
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

  onShareAppMessage() {
    return {
      title: `邀请您加入餐厅选择房间${this.data.roomCode}`,
      path: `/pages/room/detail?roomCode=${this.data.roomCode}`
    }
  }
})