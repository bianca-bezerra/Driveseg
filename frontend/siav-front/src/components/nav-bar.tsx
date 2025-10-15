import { NavigationMenu, NavigationMenuIndicator, NavigationMenuItem, NavigationMenuLink, NavigationMenuList } from "./ui/navigation-menu";

export default function NavBar() {
  return (
    <NavigationMenu className="fixed top-0 left-0 w-full justify-end max-w-none bg-indigo-900 text-white z-50 shadow-md">
      <NavigationMenuList className="w-full px-4">
        <NavigationMenuItem>
          <NavigationMenuLink asChild>
            <a href="/" className="px-4 py-3 hover:bg-indigo-800 rounded hover:text-white">
              Home
            </a>
          </NavigationMenuLink>
        </NavigationMenuItem>

        <NavigationMenuItem>
          <NavigationMenuLink asChild>
            <a href="/dashboard" className="px-4 py-2 hover:bg-indigo-800 rounded hover:text-white">
              Dashboard
            </a>
          </NavigationMenuLink>
        </NavigationMenuItem>

        <NavigationMenuItem>
          <NavigationMenuLink asChild>
            <a href="/login" className="px-4 py-2 hover:bg-indigo-800 rounded hover:text-white">
              Login
            </a>
          </NavigationMenuLink>
        </NavigationMenuItem>
      </NavigationMenuList>

      <NavigationMenuIndicator className="bg-white" />
    </NavigationMenu>

  )
}