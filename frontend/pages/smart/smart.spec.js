const app = getApp()

describe('Smart Recommendation Page', () => {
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
        selectedTags: [],
        priceRange: [0, 1000],
        isLoading: false,
        error: null
      },
      setData: jest.fn(),
      loadRestaurants: jest.fn(),
      handleTagSelect: jest.fn(),
      handlePriceChange: jest.fn(),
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

  describe('handleTagSelect', () => {
    it('should add tag to selectedTags if not selected', () => {
      page.data.selectedTags = ['火锅']
      const event = {
        currentTarget: {
          dataset: {
            tag: '烧烤'
          }
        }
      }

      page.handleTagSelect(event)
      expect(page.setData).toHaveBeenCalledWith({
        selectedTags: ['火锅', '烧烤']
      })
    })

    it('should remove tag from selectedTags if already selected', () => {
      page.data.selectedTags = ['火锅', '烧烤']
      const event = {
        currentTarget: {
          dataset: {
            tag: '烧烤'
          }
        }
      }

      page.handleTagSelect(event)
      expect(page.setData).toHaveBeenCalledWith({
        selectedTags: ['火锅']
      })
    })
  })

  describe('handlePriceChange', () => {
    it('should update price range', () => {
      const event = {
        detail: {
          value: [100, 500]
        }
      }

      page.handlePriceChange(event)
      expect(page.setData).toHaveBeenCalledWith({
        priceRange: [100, 500]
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