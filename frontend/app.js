App({
  globalData: {
    userInfo: null,
    apiBaseUrl: 'http://localhost:8000' // 后端API基础URL
  },
  
  onLaunch: function () {
    // 应用启动时的初始化操作
    console.log('App Launch')
    
    // 获取用户信息
    wx.getSetting({
      success: res => {
        if (res.authSetting['scope.userInfo']) {
          // 已经授权，可以直接调用 getUserInfo 获取头像昵称
          wx.getUserInfo({
            success: res => {
              this.globalData.userInfo = res.userInfo
            }
          })
        }
      }
    })
  },
  
  onShow: function () {
    console.log('App Show')
  },
  
  onHide: function () {
    console.log('App Hide')
  }
})