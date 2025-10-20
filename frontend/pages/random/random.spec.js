const app = getApp()

describe('Random Selection Page', () => {
  let page
  const mockRestaurants = [
    {
      id: 1,
      name: 'Test Restaurant 1',
      address: 'Test Address 1',
      rating: 4.5,
      price_range: '$$',
      cuisine_types: ['中餐', '火锅'],
      distance: 500,
      tags: ['火锅', '烧烤']
    },
    {
      id: 2,
      name: 'Test Restaurant 2',
      address: 'Test Address 2',
      rating: 4.8,
      price_range: '$$$',
      cuisine_types: ['西餐', '牛排'],
      distance: 800,
      tags: ['牛排', '红酒']
    }
  ]

  beforeEach(() => {
    page = {
      data: {
        restaurants: [],
        selectedRestaurant: null,
        isSpinning: false,
        isLoading: false,
        error: null
      },
      setData: jest.fn(),
      loadRestaurants: jest.fn(),
      startSpinning: jest.fn(),
      stopSpinning: jest.fn(),
      handleRestaurantSelect: jest.fn()
    }
  })

  describe('loadRestaurants', () => {
    it('should load restaurants successfully', () => {
      wx.request = jest.fn().mockImplementation(({ success }) => {
        success({
          data: mockRestaurants
        })
      })

      page.loadRestaurants()
      expect(page.setData).toHaveBeenCalledWith({
        restaurants: mockRestaurants,
        isLoading: false,
        error: null
      })
    })

    it('should handle loading error', () => {
      wx.request = jest.fn().mockImplementation(({ fail }) => {
        fail({ errMsg: 'request:fail' })
      })

      page.loadRestaurants()
      expect(page.setData).toHaveBeenCalledWith({
        isLoading: false,
        error: '加载餐厅数据失败'
      })
    })
  })

  describe('startSpinning', () => {
    it('should start spinning animation', () => {
      page.data.restaurants = mockRestaurants
      page.startSpinning()
      
      expect(page.setData).toHaveBeenCalledWith({
        isSpinning: true
      })
    })

    it('should stop spinning after delay', () => {
      jest.useFakeTimers()
      page.data.restaurants = mockRestaurants
      page.startSpinning()
      
      jest.advanceTimersByTime(3000)
      expect(page.setData).toHaveBeenCalledWith({
        isSpinning: false,
        selectedRestaurant: expect.any(Object)
      })
    })
  })

  describe('stopSpinning', () => {
    it('should stop spinning and select a restaurant', () => {
      page.data.restaurants = mockRestaurants
      page.stopSpinning()
      
      expect(page.setData).toHaveBeenCalledWith({
        isSpinning: false,
        selectedRestaurant: expect.any(Object)
      })
    })
  })

  describe('handleRestaurantSelect', () => {
    it('should navigate to restaurant detail page', () => {
      const restaurant = mockRestaurants[0]
      wx.navigateTo = jest.fn()

      page.handleRestaurantSelect({ currentTarget: { dataset: { restaurant } } })
      expect(wx.navigateTo).toHaveBeenCalledWith({
        url: `/pages/restaurant/detail?id=${restaurant.id}`
      })
    })
  })
}) 