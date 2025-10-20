Page({
  data: {
    hasCompletedQuestionnaire: false,
    foodTypes: [
      { id: 1, name: '川菜', checked: false },
      { id: 2, name: '粤菜', checked: false },
      { id: 3, name: '日料', checked: false },
      { id: 4, name: '西餐', checked: false },
      { id: 5, name: '火锅', checked: false },
      { id: 6, name: '烧烤', checked: false },
      { id: 7, name: '快餐', checked: false },
      { id: 8, name: '小吃', checked: false }
    ],
    budgetRanges: [
      { id: 1, name: '50元以下', checked: false },
      { id: 2, name: '50-100元', checked: false },
      { id: 3, name: '100-200元', checked: false },
      { id: 4, name: '200元以上', checked: false }
    ],
    dislikes: [],
    preferences: [],
    budget: null
  },

  onLoad() {
    // 检查是否已完成初始问卷
    const hasCompleted = wx.getStorageSync('hasCompletedQuestionnaire')
    if (hasCompleted) {
      this.setData({
        hasCompletedQuestionnaire: true,
        dislikes: wx.getStorageSync('dislikes') || [],
        preferences: wx.getStorageSync('preferences') || [],
        budget: wx.getStorageSync('budget')
      })
      this.updateCheckboxStates()
    }
  },

  updateCheckboxStates() {
    const { foodTypes, dislikes, preferences, budgetRanges, budget } = this.data
    
    // 更新食物类型选中状态
    const updatedFoodTypes = foodTypes.map(item => ({
      ...item,
      checked: dislikes.includes(item.id) || preferences.includes(item.id)
    }))
    
    // 更新预算范围选中状态
    const updatedBudgetRanges = budgetRanges.map(item => ({
      ...item,
      checked: item.id === budget
    }))
    
    this.setData({
      foodTypes: updatedFoodTypes,
      budgetRanges: updatedBudgetRanges
    })
  },

  onDislikeChange(e) {
    const { value } = e.detail
    this.setData({
      dislikes: value
    })
  },

  onPreferenceChange(e) {
    const { value } = e.detail
    this.setData({
      preferences: value
    })
  },

  onBudgetChange(e) {
    const { value } = e.detail
    this.setData({
      budget: value[0]
    })
  },

  submitQuestionnaire() {
    if (this.validateInputs()) {
      this.savePreferences()
      this.setData({
        hasCompletedQuestionnaire: true
      })
      wx.setStorageSync('hasCompletedQuestionnaire', true)
      wx.showToast({
        title: '问卷提交成功',
        icon: 'success'
      })
    }
  },

  savePreferences() {
    const { dislikes, preferences, budget } = this.data
    
    // 保存到本地存储
    wx.setStorageSync('dislikes', dislikes)
    wx.setStorageSync('preferences', preferences)
    wx.setStorageSync('budget', budget)
    
    // 调用后端API保存偏好
    wx.request({
      url: 'YOUR_API_URL/preferences',
      method: 'POST',
      data: {
        dislikes,
        preferences,
        budget
      },
      success: (res) => {
        if (res.statusCode === 200) {
          wx.showToast({
            title: '保存成功',
            icon: 'success'
          })
        } else {
          wx.showToast({
            title: '保存失败',
            icon: 'error'
          })
        }
      },
      fail: () => {
        wx.showToast({
          title: '网络错误',
          icon: 'error'
        })
      }
    })
  },

  validateInputs() {
    const { dislikes, preferences, budget } = this.data
    
    if (dislikes.length === 0 && preferences.length === 0) {
      wx.showToast({
        title: '请至少选择一个食物类型',
        icon: 'none'
      })
      return false
    }
    
    if (!budget) {
      wx.showToast({
        title: '请选择预算范围',
        icon: 'none'
      })
      return false
    }
    
    return true
  }
}) 