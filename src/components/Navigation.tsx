import Container from "react-bootstrap/Container";
import Navbar from "react-bootstrap/Navbar";
import Nav from "react-bootstrap/Nav";
import Badge from "react-bootstrap/Badge";
import { Link } from "react-router-dom";
function Navigation() {
    return (
        <Navbar bg="dark" variant="dark">
            <Container>
                <Navbar.Brand as={Link} to="/">
                    SpaceX
                </Navbar.Brand>
                <Nav className="me-auto">
                    <Nav.Link as={Link} to="/">
                        Услуги
                    </Nav.Link>
                    <Nav.Link as={Link} to="/request">
                        Заявка
                    </Nav.Link>
                </Nav>
                <div className="cart-icon">
                    <img
                        src="/images/trashbox.png"
                        alt="trash"
                        width="32"
                        height="32"
                    />
                    <Badge>
                        2
                    </Badge>
                </div>
            </Container>
        </Navbar>
    );
}
export default Navigation;