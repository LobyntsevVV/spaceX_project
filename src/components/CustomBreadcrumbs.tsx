import Breadcrumb from "react-bootstrap/Breadcrumb";
import { Link, useLocation } from "react-router-dom";
function CustomBreadcrumbs() {
    const location = useLocation();
    const pathnames =
        location.pathname
            .split("/")
            .filter(Boolean);
    return (
        <Breadcrumb className="m-3">
            <Breadcrumb.Item
                linkAs={Link}
                linkProps={{ to: "/" }}
            >
                Главная
            </Breadcrumb.Item>
            {pathnames.map((value, index) => {
                const routeTo =
                    "/" +
                    pathnames
                        .slice(0, index + 1)
                        .join("/");
                const isLast =
                    index === pathnames.length - 1;
                return (
                    <Breadcrumb.Item
                        key={routeTo}
                        active={isLast}
                        linkAs={Link}
                        linkProps={{ to: routeTo }}
                    >
                        {value}
                    </Breadcrumb.Item>
                );
            })}
        </Breadcrumb>
    );
}
export default CustomBreadcrumbs;