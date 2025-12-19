import React, { useState, useEffect, useCallback } from 'react';
import { api } from '../utils/api';
import { useOrganization } from '../hooks/useOrganization';

interface DashboardStats {
  total_contacts: number;
  total_deals: number;
  total_activities: number;
  won_deals: number;
  total_revenue: number;
  pipeline_value: number;
  deals_by_stage: Record<string, number>;
}

export const QuickStats: React.FC = () => {
  const { currentOrganization } = useOrganization();
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadStats = useCallback(async () => {
    try {
      setIsLoading(true);
      setError(null);
      const data = await api.getDashboardStats();
      setStats(data);
    } catch (err) {
      console.error('Failed to load quick stats:', err);
      setError('Failed to load stats');
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    if (currentOrganization) {
      loadStats();
    }
  }, [currentOrganization, loadStats]);

  // Calculate active deals (deals that are not closed won or closed lost)
  const activeDeals = stats
    ? stats.total_deals - (stats.deals_by_stage['Closed Won'] || 0) - (stats.deals_by_stage['Closed Lost'] || 0)
    : 0;

  // For now, we'll show total contacts as "New Contacts" 
  // In the future, this could be filtered to show only recent contacts
  const newContacts = stats?.total_contacts || 0;

  // For now, we'll show total activities as "Tasks Due"
  // In the future, this could be filtered to show only activities with due dates
  const tasksDue = stats?.total_activities || 0;

  if (!currentOrganization) {
    return null;
  }

  if (isLoading) {
    return (
      <div className="bg-gradient-to-br from-blue-50 to-purple-50 dark:from-blue-900/20 dark:to-purple-900/20 rounded-xl p-4 border border-blue-100 dark:border-blue-800/30">
        <h3 className="text-sm font-semibold text-gray-900 dark:text-white mb-2">
          Quick Stats
        </h3>
        <div className="space-y-2 text-sm">
          <div className="flex justify-between">
            <span className="text-gray-600 dark:text-gray-400">Active Deals</span>
            <span className="font-medium text-blue-600 dark:text-blue-400 animate-pulse">--</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-600 dark:text-gray-400">New Contacts</span>
            <span className="font-medium text-green-600 dark:text-green-400 animate-pulse">--</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-600 dark:text-gray-400">Tasks Due</span>
            <span className="font-medium text-orange-600 dark:text-orange-400 animate-pulse">--</span>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-gradient-to-br from-blue-50 to-purple-50 dark:from-blue-900/20 dark:to-purple-900/20 rounded-xl p-4 border border-blue-100 dark:border-blue-800/30">
        <h3 className="text-sm font-semibold text-gray-900 dark:text-white mb-2">
          Quick Stats
        </h3>
        <p className="text-xs text-red-600 dark:text-red-400">{error}</p>
      </div>
    );
  }

  return (
    <div className="bg-gradient-to-br from-blue-50 to-purple-50 dark:from-blue-900/20 dark:to-purple-900/20 rounded-xl p-4 border border-blue-100 dark:border-blue-800/30">
      <h3 className="text-sm font-semibold text-gray-900 dark:text-white mb-2">
        Quick Stats
      </h3>
      <div className="space-y-2 text-sm">
        <div className="flex justify-between">
          <span className="text-gray-600 dark:text-gray-400">Active Deals</span>
          <span className="font-medium text-blue-600 dark:text-blue-400">{activeDeals}</span>
        </div>
        <div className="flex justify-between">
          <span className="text-gray-600 dark:text-gray-400">Total Contacts</span>
          <span className="font-medium text-green-600 dark:text-green-400">{newContacts}</span>
        </div>
        <div className="flex justify-between">
          <span className="text-gray-600 dark:text-gray-400">Total Activities</span>
          <span className="font-medium text-orange-600 dark:text-orange-400">{tasksDue}</span>
        </div>
      </div>
    </div>
  );
};


