// pages/history/history.js
const app = getApp()

Page({

  /**
   * Page initial data
   */
  data: {
    historyList: [],
    loading: false
  },

  /**
   * Lifecycle function--Called when page load
   */
  onLoad(options) {
    this.loadHistory()
  },

  /**
   * Lifecycle function--Called when page is initially rendered
   */
  onReady() {

  },

  /**
   * Lifecycle function--Called when page show
   */
  onShow() {
    this.loadHistory()
  },

  /**
   * Lifecycle function--Called when page hide
   */
  onHide() {

  },

  /**
   * Lifecycle function--Called when page unload
   */
  onUnload() {

  },

  /**
   * Page event handler function--Called when user drop down
   */
  onPullDownRefresh() {

  },

  /**
   * Called when page reach bottom
   */
  onReachBottom() {

  },

  /**
   * Called when user click on the top right corner to share
   */
  onShareAppMessage() {

  },

  /**
   * Load history data
   */
  loadHistory() {
    this.setData({ loading: true })
    
    wx.request({
      url: `${app.globalData.apiBaseUrl}/api/user/history`,
      method: 'GET',
      header: {
        'Authorization': `Bearer ${wx.getStorageSync('token')}`
      },
      success: (res) => {
        if (res.statusCode === 200) {
          this.setData({
            historyList: res.data
          })
        } else {
          wx.showToast({
            title: '获取历史记录失败',
            icon: 'none'
          })
        }
      },
      fail: (err) => {
        console.error('获取历史记录失败', err)
        wx.showToast({
          title: '网络错误',
          icon: 'none'
        })
      },
      complete: () => {
        this.setData({ loading: false })
        wx.stopPullDownRefresh()
      }
    })
  },

  /**
   * View history detail
   */
  viewHistoryDetail(e) {
    const id = e.currentTarget.dataset.id
    wx.navigateTo({
      url: `/pages/history/detail?id=${id}`
    })
  }
})