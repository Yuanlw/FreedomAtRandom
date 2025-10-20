const app = getApp()

Page({
  data: {
    id: null,
    type: 'preference', // 'preference' or 'dislike'
    name: '',
    weight: 3,
    description: '',
    enabled: true
  },

  onLoad(options) {
    if (options.id) {
      this.setData({
        id: options.id,
        type: options.type || 'preference'
      })
      this.loadPreference()
    } else {
      this.setData({
        type: options.type || 'preference'
      })
    }
  },

  loadPreference() {
    wx.showLoading({
      title: '加载中...'
    })

    const url = this.data.type === 'preference' 
      ? `${app.globalData.baseUrl}/api/user/preferences/${this.data.id}`
      : `${app.globalData.baseUrl}/api/user/dislikes/${this.data.id}`

    wx.request({
      url,
      method: 'GET',
      header: {
        'Authorization': `Bearer ${wx.getStorageSync('token')}`
      },
      success: (res) => {
        if (res.statusCode === 200) {
          this.setData({
            name: res.data.name,
            weight: res.data.weight,
            description: res.data.description,
            enabled: res.data.enabled
          })
        } else {
          wx.showToast({
            title: '加载失败',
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
        wx.hideLoading()
      }
    })
  },

  onNameInput(e) {
    this.setData({
      name: e.detail.value
    })
  },

  onWeightChange(e) {
    this.setData({
      weight: e.detail.value
    })
  },

  onDescriptionInput(e) {
    this.setData({
      description: e.detail.value
    })
  },

  onEnabledChange(e) {
    this.setData({
      enabled: e.detail.value
    })
  },

  savePreference() {
    if (!this.data.name) {
      wx.showToast({
        title: '请输入名称',
        icon: 'none'
      })
      return
    }

    wx.showLoading({
      title: '保存中...'
    })

    const data = {
      name: this.data.name,
      weight: this.data.weight,
      description: this.data.description,
      enabled: this.data.enabled
    }

    const url = this.data.id
      ? (this.data.type === 'preference'
        ? `${app.globalData.baseUrl}/api/user/preferences/${this.data.id}`
        : `${app.globalData.baseUrl}/api/user/dislikes/${this.data.id}`)
      : (this.data.type === 'preference'
        ? `${app.globalData.baseUrl}/api/user/preferences`
        : `${app.globalData.baseUrl}/api/user/dislikes`)

    wx.request({
      url,
      method: this.data.id ? 'PUT' : 'POST',
      header: {
        'Authorization': `Bearer ${wx.getStorageSync('token')}`
      },
      data,
      success: (res) => {
        if (res.statusCode === 200 || res.statusCode === 201) {
          wx.showToast({
            title: '保存成功',
            icon: 'success'
          })
          setTimeout(() => {
            wx.navigateBack()
          }, 1500)
        } else {
          wx.showToast({
            title: '保存失败',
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
        wx.hideLoading()
      }
    })
  },

  deletePreference() {
    wx.showModal({
      title: '提示',
      content: '确定要删除吗？',
      success: (res) => {
        if (res.confirm) {
          wx.showLoading({
            title: '删除中...'
          })

          const url = this.data.type === 'preference'
            ? `${app.globalData.baseUrl}/api/user/preferences/${this.data.id}`
            : `${app.globalData.baseUrl}/api/user/dislikes/${this.data.id}`

          wx.request({
            url,
            method: 'DELETE',
            header: {
              'Authorization': `Bearer ${wx.getStorageSync('token')}`
            },
            success: (res) => {
              if (res.statusCode === 200) {
                wx.showToast({
                  title: '删除成功',
                  icon: 'success'
                })
                setTimeout(() => {
                  wx.navigateBack()
                }, 1500)
              } else {
                wx.showToast({
                  title: '删除失败',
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
              wx.hideLoading()
            }
          })
        }
      }
    })
  }
}) 