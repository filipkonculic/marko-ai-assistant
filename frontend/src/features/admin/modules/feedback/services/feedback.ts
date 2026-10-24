import { request } from '../../../../../services/http'
import type { FeedbackDetail, FeedbackListItem } from '../types'

const basePath = '/chat/feedback'

export const listFeedback = () => request<FeedbackListItem[]>(`${basePath}/`)
export const getFeedback = (feedbackId: number) =>
  request<FeedbackDetail>(`${basePath}/${feedbackId}/`)
