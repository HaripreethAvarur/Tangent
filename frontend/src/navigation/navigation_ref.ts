// A handle on navigation for things drawn above all screens (the reveal sheet), which live outside any navigator.

import { createNavigationContainerRef } from "@react-navigation/native"; // the standard way to navigate from anywhere

import { MainStackParams } from "./navigation_types"; // screen names

export const navigationRef = createNavigationContainerRef<MainStackParams>();
