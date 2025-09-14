import { createContext } from 'react';
import { Notifications } from '@mantine/notifications';
import { notifications } from '@mantine/notifications';

export const NotificationContext = createContext<typeof notifications>(notifications);

export const NotificationContextProvider = (props : any) => {
  return (
    <NotificationContext.Provider value={notifications}>
      <Notifications />
      {props.children}
    </NotificationContext.Provider>
  )
}